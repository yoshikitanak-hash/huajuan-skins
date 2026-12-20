# 画卷 · 第一季 | Huajuan Season One

五套 Codex Dream Skin 主题。先下载单套 ZIP，在 Dream Skin 主题库中导入，再选择应用。预览展示背景画，实际界面随客户端版本变化。

Download a ZIP below and import it in Codex Dream Skin. Background previews are shown below. Windows import and safe CSS validation passed. Live rendering and macOS remain unverified.

| 背景 | 下载 | 设计 |
| --- | --- | --- |
| ![长夏](tape.png) | [长夏 · Endless Summer](packages/tape.zip?raw=1) | 橄榄绿、黄绿落日与磁带刻度 |
| ![要塞都市](fortress.png) | [要塞都市 · Fortress](packages/fortress.zip?raw=1) | 青黑色山脊、橙日与高压线 |
| ![赤冬](winter.png) | [赤冬 · Red Winter](packages/winter.zip?raw=1) | 旧纸色、街灯和飞鸟 |
| ![秋水](autumn.png) | [秋水 · Autumn](packages/autumn.zip?raw=1) | 淡紫色水面与红叶 |
| ![放课后](school.png) | [放课后 · After School](packages/school.zip?raw=1) | 暮紫窗格与楼梯 |

## 自带壁纸 | Personal wallpapers

在仓库根目录使用 Python 3.10 或更新版本。将五张有权使用的 PNG 放到仓库外的 my-art 文件夹，每张不超过 10 MiB。文件名依次为 tape.png、fortress.png、winter.png、autumn.png、school.png。建议横幅构图，主要景物靠右。

Place five PNGs named as above in a sibling my-art folder. The command creates separate local packages. Keep personal assets outside Git.

~~~sh
python season-one/build.py --art ../my-art --out ../my-packages
~~~

## 重新构建 | Rebuild

直接执行第一条命令即可打包。后两条命令仅用于重绘公开版背景。

~~~sh
python season-one/build.py
python -m pip install Pillow
python season-one/landscapes.py
~~~

公开版背景由 landscapes.py 绘制。代码按仓库 MIT 许可发布，公开版背景及预览采用 CC BY 4.0，署名 Huajuan contributors。个人壁纸不在授权范围内。

Code is MIT. Public artwork and previews by Huajuan contributors are CC BY 4.0. Personal images are excluded.
