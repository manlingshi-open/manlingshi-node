# 本镜像不含任何模型权重

"漫灵师算力节点（MiniMax H3）"的应用镜像和社区镜像里只有运行环境：

- 平台的基础镜像（系统软件包、Python、PyTorch、CUDA 运行库）：应用镜像用 AutoDL.Art 的，社区镜像用 AutoDL 的
- ComfyUI 源码和它的 Python 依赖
- 说明页和许可文件，在 `/root/manlingshi-node/`；社区镜像里这个目录是公开仓库的一份 clone，另带检查脚本
- 漫灵师的部署器 `mls-node` 和节点代理 `mls-gpu-service`：只在应用镜像里预装；社区镜像里没有，部署时由漫灵师桌面版传到实例上

**镜像里没有 MiniMax H3，也没有其他任何模型的权重文件。**

## MiniMax H3 从哪里来

- 只有在漫灵师桌面版里用专业版账号、经 SSH 部署之后，节点才准备 MiniMax H3。单独开机不会下载、加载或运行任何模型。
- 在 AutoDL.Art 开的实例上，实例上已经有 AutoDL.Art 公共模型里与漫灵师清单逐个校验一致（大小和 SHA-256 都对上）的文件，就直接使用。这些文件由平台其他用户上传，不是漫灵师提供的，漫灵师也没有修改它们。
- 没有一致的文件，就从漫灵师的存储下载。这一路只向漫灵师专业版用户、在中国大陆网络下提供。
- 每个模型目录里有部署时写入的 LICENSE（许可全文）、NOTICE、PROVENANCE（每个文件的实际来源和 SHA-256）。

## 使用限制

- MiniMax H3 按《MiniMax H3 社区许可协议》提供。使用 MiniMax H3，就要遵守这份协议。许可全文：https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE（同一份的副本在本目录 `MiniMax-H3-LICENSE.txt`）
- 须遵守协议第 V 节和附件 A 的使用限制，其中包括：协议不允许在欧盟、英国、韩国、美国使用；不得用 MiniMax H3 或它的输出改进其他人工智能模型。
- 漫灵师只在中国大陆提供 MiniMax H3。
- **本应用和本镜像非 MiniMax 官方，与 MiniMax 没有合作关系。**
