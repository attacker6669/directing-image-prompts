<p align="right">
  <a href="./README.md"><img alt="English" src="https://img.shields.io/badge/lang-English-blue.svg"></a>
  <a href="./README.zh-CN.md"><img alt="简体中文" src="https://img.shields.io/badge/lang-%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87-red.svg"></a>
</p>

# 图像提示词导演

`directing-image-prompts` 是一个 Codex skill，用于以导演级视觉控制来撰写、审查和改写 AI 图像生成提示词。它会把“电影感”“恐怖”“高级”“史诗感”这类模糊想法，转化为具体的镜头、构图、尺度、材质、光照、色彩和平台约束。

## 风格展示

![由导演式提示词生成的写实电影感沙漠沙虫场景](./assets/style-showcase-sandworm.png)

## 为什么需要这个 Skill

许多弱提示词的问题在于堆叠形容词，而不是在“导演”画面。这个 skill 使用一种视觉因果工作流：

```text
意图 -> 镜头 -> 构图 -> 尺度 -> 主体物理属性 -> 环境 -> 光照 -> 色彩 -> 约束
```

目标不是写更长的提示词，而是写出图像模型能够稳定渲染、视觉优先级清晰的提示词。

## 包含内容

- `SKILL.md` 中的精简 Codex skill 入口
- 面向 Midjourney、Stable Diffusion、SDXL、Flux、DALL-E、OpenAI image models、Leonardo 和通用提示词的平台指导
- 将情绪转化为可渲染视觉决策的机制参考
- 人像、产品、海报、建筑/室内、缩略图、概念艺术和电影级尺度场景的用途配方
- 负面提示词和排除规则指导
- 提示词审查量表
- 可复用提示词模板
- `prompt_lint.py` 质量检查器
- `image_prompt.py` 模板辅助工具
- 提示词检查器的单元测试

## 仓库结构

```text
directing-image-prompts/
  SKILL.md
  README.md
  README.zh-CN.md
  agents/
    openai.yaml
  assets/
    style-showcase-sandworm.png
    templates/
      architecture-interior.txt
      cinematic-scale.txt
      portrait.txt
      poster-cover.txt
      product.txt
      social-thumbnail.txt
  references/
    examples.md
    negative-constraints.md
    platform-profiles.md
    prompt-audit-rubric.md
    purpose-recipes.md
    visual-mechanisms.md
  scripts/
    image_prompt.py
    prompt_lint.py
  tests/
    test_prompt_lint.py
```

## 快速开始

在 Codex 中使用这个 skill：

```text
Use $directing-image-prompts to turn this idea into a cinematic image prompt: a lone explorer facing a colossal machine buried in the desert.
```

审查已有提示词：

```text
Use $directing-image-prompts to audit and improve this prompt for Stable Diffusion: "a beautiful sci-fi city, epic, ultra detailed".
```

适配到特定平台：

```text
Use $directing-image-prompts to rewrite this product image prompt for Midjourney.
```

## CLI 辅助工具

运行提示词检查器：

```bash
python scripts/prompt_lint.py --text "Photoreal product photo, 85mm lens, centered composition..." --platform portable
```

可以直接检查中文、英文和中英混写的提示词，像“采用35mm俯拍”这样连写也能识别。JSON 字段和冲突标签沿用英文。

```bash
python -X utf8 scripts/prompt_lint.py --text "游戏概念图，采用35mm俯拍，车辆居中占画面60%，磨砂金属，森林薄雾，侧逆光，冷色调。负面提示词：水印、乱码" --platform sdxl --json
```

把排除项放在末尾，用 `负面提示词：`、`Negative:` 或 `--no` 引出。比如“广角拍摄，负面提示词：长焦”不会触发镜头冲突，单独在负面清单中写“长焦”也不会得到镜头分。

输出 JSON：

```bash
python scripts/prompt_lint.py --text "<prompt>" --platform stable-diffusion --json
```

列出内置模板：

```bash
python scripts/image_prompt.py list-templates
```

查看模板：

```bash
python scripts/image_prompt.py show-template cinematic-scale
```

创建提示词脚手架：

```bash
python scripts/image_prompt.py scaffold --purpose product --brief "luxury perfume bottle" --platform openai
```

## 示例

弱提示词：

```text
A terrifying giant sandworm in the desert, cinematic, epic, ultra detailed.
```

导演式提示词：

```text
Photoreal cinematic desert scene, low-angle camera near human chest height, super-telephoto compression. A colossal circular sandworm mouth bursts from a dense ochre sandstorm and fills the upper four-fifths of the frame; five small desert warriors stand along the bottom edge as scale anchors. The mouth rim is matte, dry, mineral-like, eroded cracked strata; the rest of the body disappears into dust. Focus locks on the deep black radial interior. No sky, horizon, buildings, vegetation, or civilization. Hard sunlight from the upper right diffuses through airborne sand, with soft-edged shadows, weak rim light, low saturation, warm high-key contrast, fine film grain. Negative: no glossy skin, no cartoon style, no logo.
```

## 验证

运行测试：

```bash
python -X utf8 -m unittest discover -s tests -v
```

使用 Codex skill creator 的验证器检查 skill 元数据：

```bash
python -X utf8 path/to/quick_validate.py path/to/directing-image-prompts
```

这些脚本只使用 Python 标准库模块。

## 设计说明

这个 skill 不是随机提示词标签生成器。它是一套导演式提示词系统：帮助 Codex 选择能够创造目标观感的视觉机制。只在需要时读取参考文件，让主入口 `SKILL.md` 保持紧凑。
