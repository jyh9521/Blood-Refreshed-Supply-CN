# 《血祭：鲜血焕新》简体中文汉化

这是 PC 版《血祭：鲜血焕新》（*Blood: Refreshed Supply*）的简体中文补丁工程，包括主战役和三部附加战役《隐秘通道》《死亡之愿》《骨髓》。仓库里只有工具、译文和文档，补丁要用自己的正版游戏在本地生成。

**当前状态：测试版。** 菜单、字幕、招牌和三部附加战役的开头已在 Steam 版里看过，还没有从头到尾通关，多人游戏也没有测试。结果见 [测试](docs/TESTING.md)。

## 安装

先按下文“从源码构建”生成补丁，再执行：

```powershell
python tools/install.py --game "<游戏目录>"
```

启动游戏时语言保持 English。补丁替换的是英文文本，选其他语言会显示该语言的原文。

脚本做两件事：把 `BloodCN.kpf` 放进 `mods` 和各附加战役的文件夹；把 `movie` 和 `addons` 里的英文字幕换成中文，原文件在旁边留一份 `.srt.original`。游戏只从散装文件读字幕，所以这部分只能替换。Steam 更新或校验文件后字幕可能变回英文，再运行一次脚本即可。卸载并恢复原字幕：

```powershell
python tools/install.py --game "<游戏目录>" --remove
```

安装和卸载前要先退出游戏。

## 覆盖范围

| 内容 | 状态 |
|---|---|
| 菜单、设置、提示、剧情、成就名称和说明 | 已翻译，共 2520 条 |
| 过场动画字幕 | 已翻译，共 70 条，配音保留英文 |
| 中文字体 | 四种点阵字体和五种矢量字体都补上了汉字 |
| 场景里的招牌、海报、墓碑、路牌，标题画面，帮助图，状态栏 | 已按原图风格重绘 133 张 |
| 带字的立体模型，如到站牌、花圈、弹药箱、墓碑 | 已改 19 个 |
| 主菜单标志 | 已重绘为《血祭：鲜血焕新》 |
| 公司标志、看不清的小字 | 保留原样 |
| 附加战役列表里的名称、Night Dive 的制作人员职务 | 写在程序里或取自文件夹名，保留英文 |

《骨髓》的两段片头是视频，画面里的英文字标没有改，游戏也没有为它提供字幕。Steam 的成就列表由 Steam 提供，不受补丁影响。

开发时使用 Steam 版（buildid 24378648）。其他版本没有测试，构建时会核对所用文件的校验值，不一致就停止。

## 已知问题

关卡里有些英文是用单个字母拼在墙上的，例如第一章嘉年华的 ROTTEN CANDY、SEEING IS BELIEVING 和 FORTUNES，60 多张地图里都有。这些字没有翻译，改关卡文件可能影响旧存档和联机。

## 从源码构建

需要 Python 3.12 或更新版本，以及放有下列字体文件的文件夹：

| 文件 | 字体 |
|---|---|
| `NotoSansSC-VF.ttf` | [思源黑体可变字体](https://github.com/google/fonts/tree/main/ofl/notosanssc) |
| `NotoSerifSC-VF.ttf` | [思源宋体可变字体](https://github.com/google/fonts/tree/main/ofl/notoserifsc) |
| `ZCOOLQingKeHuangYou-Regular.ttf` | [站酷庆科黄油体](https://github.com/google/fonts/tree/main/ofl/zcoolqingkehuangyou) |
| `ZCOOLXiaoWei-Regular.ttf` | [站酷小薇体](https://github.com/google/fonts/tree/main/ofl/zcoolxiaowei) |
| `ZCOOLKuaiLe-Regular.ttf` | [站酷快乐体](https://github.com/google/fonts/tree/main/ofl/zcoolkuaile) |
| `MaShanZheng-Regular.ttf` | [马善政毛笔楷书](https://github.com/google/fonts/tree/main/ofl/mashanzheng) |
| `LongCang-Regular.ttf` | [龙藏体](https://github.com/google/fonts/tree/main/ofl/longcang) |
| `LXGWMarkerGothic-Regular.ttf` | [霞鹜漫黑](https://github.com/lxgw/LxgwMarkerGothic) |
| `LXGWWenKaiGB-Medium.ttf` | [霞鹜文楷 GB](https://github.com/lxgw/LxgwWenkaiGB) |
| `fusion-pixel-12px-monospaced-zh_hans.ttf` | [缝合像素字体](https://github.com/TakWolf/fusion-pixel-font) |

在仓库根目录执行，`<游戏目录>` 和 `<字体目录>` 换成实际路径：

```powershell
python -m pip install -r requirements.txt
python tools/build.py --game "<游戏目录>" --fonts "<字体目录>"
```

约半分钟生成，脚本只读取游戏目录，结果写在 `dist/`。运行单元测试：

```powershell
python -m unittest discover -s tests
```

## 参与翻译

译文在 `locales/zh-CN/strings.tsv` 和 `locales/zh-CN/subtitles.tsv`，每行有条目名、原文校验值和译文。图片的文字和位置写在 `tools/recipes.py`，每张图一个函数。译名见 [名词表](docs/GLOSSARY.md)，格式和引擎的限制见 [技术记录](docs/TECHNICAL.md)。反馈问题时请附截图、所在关卡和游戏版本。

## 许可与致谢

- 代码使用 [MIT 许可](LICENSE)，译文使用 [CC BY-SA 4.0](LICENSE-translations.md)。
- 补丁里的中文字形来自上表的字体，均使用 SIL Open Font License 1.1。
- 游戏及其素材的权利归原权利人所有。生成的补丁包含原版字体里的拉丁字形和原版图片的画面，公开分发前需要确认权利人的许可。
