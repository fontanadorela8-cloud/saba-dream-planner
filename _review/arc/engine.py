"""GPU generation and a separate, fallible CPU detection pass. No API keys."""
import os

def select_arc(names):
    candidates=[i for i,n in enumerate(names) if 'arc' in n.lower()]
    if not candidates:
        raise RuntimeError(f'找不到 Intel Arc XPU。請更新 Intel 顯示驅動。偵測結果 {names}')
    return candidates[0]

def detection_valid(fish, leopard):
    # Reject detections that use essentially the same region for both animals.
    for f in fish:
        for l in leopard:
            x=max(0,min(f[2],l[2])-max(f[0],l[0]))
            y=max(0,min(f[3],l[3])-max(f[1],l[1]))
            area=lambda b:(b[2]-b[0])*(b[3]-b[1])
            if min(area(f),area(l))>0 and x*y < 0.65*min(area(f),area(l)):
                return True
    return False

def prompt_for(prompt):
    # Keep the species and story ahead of the CLIP token limit.
    style=prompt.split('3508. ',1)[1].split('. Two distinct',1)[0]
    story=prompt.split('They ',1)[1].split('. Free composition',1)[0]
    text=('blue striped mackerel fish and golden spotted leopard cub, dynamic composition, '
          +style+', '+story+', soft pale central wash, full bleed detailed storybook art')
    return text

class Arc:
    def __init__(self,mode="standard",benchmark=False):
        import torch
        self.torch=torch
        names=[torch.xpu.get_device_name(i) for i in range(torch.xpu.device_count())]
        idx=select_arc(names)
        torch.xpu.set_device(idx)
        self.device=f'xpu:{idx}'
        self.gpu=names[idx]
        self.mode=mode
        self.steps=4 if mode=='fast' else 30
        print('GPU',names[idx],torch.__version__,flush=True)
        from diffusers import StableDiffusionXLPipeline
        if not benchmark:
            from transformers import Owlv2Processor, Owlv2ForObjectDetection
            detector=os.getenv('SABA_OWL','google/owlv2-base-patch16-ensemble')
            self.processor=Owlv2Processor.from_pretrained(detector)
            self.detector=Owlv2ForObjectDetection.from_pretrained(detector).eval()
        base=os.getenv('SABA_SDXL','stabilityai/stable-diffusion-xl-base-1.0')
        extra={}
        if mode=='fast':
            from diffusers import UNet2DConditionModel
            from huggingface_hub import hf_hub_download
            from safetensors.torch import load_file
            from accelerate import init_empty_weights
            weights=os.getenv('SABA_LIGHTNING') or hf_hub_download(
                'ByteDance/SDXL-Lightning','sdxl_lightning_4step_unet.safetensors')
            config=UNet2DConditionModel.load_config(base,subfolder='unet')
            with init_empty_weights():
                unet=UNet2DConditionModel.from_config(config)
            unet.load_state_dict(load_file(weights),strict=True,assign=True)
            extra['unet']=unet.to(dtype=torch.float16)
        self.pipe=StableDiffusionXLPipeline.from_pretrained(
            base,torch_dtype=torch.float16,variant='fp16',use_safetensors=True,
            add_watermarker=False,**extra)
        if mode=='fast':
            from diffusers import EulerDiscreteScheduler
            self.pipe.scheduler=EulerDiscreteScheduler.from_config(
                self.pipe.scheduler.config,timestep_spacing='trailing')
        self.pipe.enable_vae_tiling()
        if os.getenv('SABA_LOW_MEMORY')=='1':
            self.pipe.enable_sequential_cpu_offload(device=self.device)
            self.pipe.enable_attention_slicing(1)
        else:
            self.pipe.enable_model_cpu_offload(device=self.device)
        self.pipe.set_progress_bar_config(disable=True)

    def generate(self, prompt,seed):
        torch=self.torch
        text=prompt_for(prompt)
        with torch.inference_mode():
            image=self.pipe(prompt=text,negative_prompt='letters, words, watermark, logo, grids, contact sheet, borders, collage of pages, deformed',
                width=2496,height=3520,num_inference_steps=self.steps,guidance_scale=0.0 if self.mode=="fast" else 6.5,
                generator=torch.Generator(device='cpu').manual_seed(seed)).images[0]
        if image.size!=(2496,3520):
            raise RuntimeError('模型輸出尺寸不符，不放大')
        return image.crop((8,6,2488,3514))

    def detect(self,image):
        torch=self.torch
        queries=['a blue striped mackerel fish','a fish with fins and tail',
                 'a spotted leopard cub','a leopard with black rosettes']
        boxes=[[],[]]
        # Full page and overlapping upper/lower crops in page coordinates.
        h=image.height
        for top,end in ((0,h),(0,3*h//5),(2*h//5,h)):
            region=image.crop((0,top,image.width,end))
            inputs=self.processor(text=[queries],images=region,return_tensors='pt')
            with torch.inference_mode():
                pred=self.detector(**inputs)
            scores,labels=pred.logits[0].sigmoid().max(dim=-1)
            for idx in (scores>=.15).nonzero().flatten().tolist():
                cx,cy,w,h=pred.pred_boxes[0,idx].tolist()
                # OWLv2 pads inputs to a square before resizing.
                side=max(region.size)
                box=[(cx-w/2)*side,(cy-h/2)*side+top,(cx+w/2)*side,(cy+h/2)*side+top]
                if cx*side<region.width and cy*side<region.height and min(w,h)*side>=25:
                    boxes[int(labels[idx])//2].append(box)
            if detection_valid(*boxes):break
        return detection_valid(*boxes),list(map(len,boxes))
