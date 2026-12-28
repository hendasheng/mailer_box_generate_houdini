# Mailer Box Generate v0.1 for Houdini

可调尺寸、折叠、开合和切口瓦楞的飞机盒 SOP。正面朝 +Z，Y 向上。使用 Houdini Indie 22.0.508 制作。

**安装入口为 [otls/mailer_box_generate.0.1.hdalc](otls/mailer_box_generate.0.1.hdalc)**。节点类型 `mailer_box_generate::0.1`，定义版本 `0.1.0`。使用兼容 Houdini Indie 的许可。

## 快速开始

1. 在 Houdini 的 **Assets → Install Asset Library** 中选择上述资产库。
2. 进入 Geometry，按 Tab 搜索 **Mailer Box Generate v0.1**。无需连接输入。
3. 保持「折叠」为 1，拖动「开合」预览开盖。需要看平铺刀版时，把「折叠」设为 0。
4. 开启「瓦楞切口」检查近景。调整尺寸和构图时可关闭以降低面数。

安装后可直接打开 [示例工程](examples/mailer_box_generate.hiplc)。进入 `/obj/MAILER_BOX` 选择 `MAILER_BOX_GENERATE_v0_1` 调参，切换下游 Null 的显示旗标查看各路输出。

## 输出

| 索引 | 示例节点 | 内容 |
| --- | --- | --- |
| 0 | OUT_MAILER | 主模型。合并、焊接、三角化和分类法线处理后，以闭盒状态对齐 |
| 1 | OUT_FLAT_UV | 折叠前的平铺纸板和印刷 UV，不含局部瓦楞细节或闭盒对齐 |
| 2 | CHECK_MAILER | 当前姿态的相交点。没有命中时为空 |

## 参数

| 控制 | 默认值 | 说明 |
| --- | --- | --- |
| 尺寸 XYZ | 300 × 80 × 200 mm | X 宽、Y 高、Z 深，以折线计。X 最小 180，Y 最小 40。Z 小于 40 时请检查结构 |
| 纸厚 | 1.5 mm | 1–1.5 mm，实际外尺寸还包括纸厚和装配间隙 |
| 折叠 / 开合 | 1 / 1 | 折叠从平铺到组装。仅折叠等于 1 时可调开合。开合为 0 时闭合，1 时打开 |
| 主盖后仰 / 前盖相对角 | 45° / −20° | 主盖以竖直为基准，前盖相对于主盖。开盖时两耳内折 |
| 瓦楞切口 | 关闭 | 仅在切口内侧生成芯纸及面纸边缘，内部留空 |
| 切口深度 / 楞距 | 3.5 / 3.2 mm | 深度范围 3–5 mm，短边及尖角局部收窄 |
| 面纸 / 芯纸 | 0.18 / 0.12 mm | 分别控制纸层厚度 |
| 每楞细分 / 瓦楞方向旋转 90° | 12 / 关闭 | 提高细分会增加面数。开启瓦楞切口后才能切换楞向 |

印刷面使用顶点 UV。1001 用于成盒外面，1002 用于内面，1003 用于切口。修改尺寸后重新核对设计稿。资产不包含印刷设计稿或渲染材质。

## 维护

正式定义在 `otls/`。示例引用外部库。节点网络、参数界面、非默认参数、VEX 与 Python SOP 的只读快照在 `src/`。

参阅[开发说明](docs/DEVELOPMENT.md)及[验证记录](docs/VALIDATION.md)。瓦楞和压痕是视觉近似，打样前应另行核对制造尺寸和锁合余量。

## 许可

本仓库采用 [MIT + No Capture License (MITNC-1.1)](LICENSE)，标识符为 `LicenseRef-MITNC-1.1`。这是附带限制条件的源码可用许可，具体条款见仓库根目录 LICENSE。协议来源为 [the-shop/mitnc v1.1](https://github.com/the-shop/mitnc/blob/v1.1/LICENSE)。Houdini 文件仍需兼容的 SideFX 软件许可。
