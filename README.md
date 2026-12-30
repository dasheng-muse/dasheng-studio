# 大圣画室 · Dasheng Studio

一个面向 Windows 用户的中文绘画界面，使用本机 ComfyUI 运行 Anima。输入中文，选风格和尺寸，点击「开始画图」。不需要在节点图里接线。

## 可以做什么

- 切换动漫、国风、赛博朋克、水彩、像素等提示词预设，也可直接使用自定义描述。
- 支持本机中英翻译、六种尺寸和每次 1–4 张图。多张图分次排队。
- 可选 Turbo 加速、画面增强或其他匹配 Anima 的 LoRA。
- 自动保存 PNG，点击历史作品可预览及下载。PNG 可能含有提示词，分享前请检查。

## 从源码运行

本仓库提供界面与工作流。首次准备环境需要联网，模型和 ComfyUI 需另行下载。开发环境为 Windows 10、RTX 4070 Ti 12 GB、32 GB 内存和 ComfyUI 0.50.0。

1. 下载本仓库并解压。在与 `studio.py` 相同的目录下解压 [ComfyUI Windows NVIDIA 便携版](https://docs.comfy.org/installation/comfyui_portable_windows)，确保有 `ComfyUI_windows_portable/python_embeded/python.exe`。
2. 从 [Anima 的 split_files](https://huggingface.co/circlestone-labs/Anima/tree/main/split_files) 下载前三个文件，从 [官方 LoRA](https://huggingface.co/circlestone-labs/Anima-Official-LoRAs/tree/main) 下载后两个。下表路径相对于 `ComfyUI_windows_portable/ComfyUI/models/`。

| 目录 | 文件 |
| --- | --- |
| diffusion_models | anima-base-v1.0.safetensors |
| text_encoders | qwen_3_06b_base.safetensors |
| vae | qwen_image_vae.safetensors |
| loras | anima-turbo-lora-v0.2.safetensors（可选） |
| loras | anima-highres-aesthetic-boost.safetensors（可选） |

3. 自由输入中文需要 [Helsinki-NLP/opus-mt-zh-en](https://huggingface.co/Helsinki-NLP/opus-mt-zh-en/tree/main)。在 `studio.py` 旁新建 `translate` 目录，放入该仓库的 config.json、generation_config.json、pytorch_model.bin、source.spm、target.spm、tokenizer_config.json 和 vocab.json。只用英文或内置示例可跳过。翻译依赖便携版内的 PyTorch、Transformers 和 SentencePiece。
4. 请先退出占用 8188 端口的其他 ComfyUI，双击 `start.cmd`，等待浏览器打开 [本机画室](http://127.0.0.1:8197)。保持窗口运行。选择「大圣」示例，默认方图，点击「开始画图」，确认 `output/Dasheng` 中出现新 PNG。

## 常见问题

- 如果界面一直显示正在唤醒，请检查启动窗口和 8188 端口。已有 ComfyUI 服务会被复用，此时请确保它的输出目录指向本项目的 `output`。
- 中文翻译不准确时，点「转成英文」后自行调整。内置示例使用预先写好的英文提示词。
- 本机端口为 8197 和 8188，没有账号验证，请勿转发至公网。历史作品保存在本机。

## 许可

本仓库的原创代码按 [MIT](LICENSE) 发布。第三方软件和模型各自适用原许可，不随本仓库分发。尤其注意 [Anima 的非商业许可及生成结果条款](https://huggingface.co/circlestone-labs/Anima/blob/main/LICENSE.md)。MIT 授权不涵盖第三方模型权重或 LoRA。
