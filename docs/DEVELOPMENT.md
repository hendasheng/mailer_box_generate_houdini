# 开发与交接

以 `otls/mailer_box_generate.0.1.hdalc` 中的外部定义为维护入口。资产类型版本 0.1，定义版本 0.1.0。兼容修订用 Git 跟踪。破坏接口兼容性时保留旧定义并引入新类型版本。

## 网络

- 从原 geo4 保留生成链与节点布局。三个 Output SOP 依次连接 OUT_MAILER、PRINT_UV、CHECK_MAILER。示例的 MAILER_BOX 对象只保留默认页签。菜单名 Mailer Box Generate v0.1 随类型版本更新。
- flat_blank_topology 使用定义中的四个隐藏基准参数。尺寸变化由 SIZE_FLAT_BLANK 和 VEX_hinges 处理。修改基准会影响按原始坐标识别的切口和折线。
- 公共参数链接到 FOLD_CTRL。STATIC_SCORE_MESH 建立纸层和压痕网格，PRINT_UV 计算平面坐标，VEX_hinges 计算姿态。CLOSED_REFERENCE 通过表达式读取折叠代码并将开合与折叠固定到闭合状态。若更改通道引用，需同步检查表达式和 Match Size。
- CUT_RIBBONS_REST 在平铺状态计算边缘细节。follow_fold 将细节映射到折叠网格。应保持开合与折叠通道不触发切口模板重建。
- qa_seams 和 qa_faces 位于主链上，随后计算分类法线。不要根据名称把这两个节点误当成可删除的诊断分支。

## 修改与验证

1. 在独立场景安装仓库库文件并创建实例。核对定义路径，使用 Allow Editing of Contents 维护内部节点。
2. 使用 Save Node Type 保存定义，确认独立实例可加载。仅保存示例 HIP 不会更新外部定义。
3. 读取已计算实例的节点、连线、非默认参数和模板，更新 src 下三个 JSON。将 Wrangle 的求值代码和 Python SOP 内容分别输出至 vex 和 python。CLOSED_REFERENCE 的原始表达式见 parameters.json。
4. 更新 docs/asset_help.txt 和库内 Help，测试三路输出并记录结果。二进制库和可读快照应同步提交。

快照用于审查和差异比较，不保证能无损重建 HDA。Python SOP 使用 Houdini 的 hou 和 NumPy。没有把原生产 HIP、外部导出路径或材质打入资产。
