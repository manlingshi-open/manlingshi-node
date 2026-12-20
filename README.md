# 漫灵师算力节点（MiniMax H3）

这是漫灵师专业版的算力节点运行环境，由武汉高真科技有限公司发布。用它开机后，在漫灵师桌面版里用专业版账号连接部署，就能用 MiniMax H3 生成；**单独开机不能生成**。

**本镜像不含任何模型权重。** 部署时，实例上如果已有与漫灵师清单逐个校验一致的 MiniMax H3 文件就直接使用，没有就由漫灵师向专业版用户下发。

**本镜像非 MiniMax 官方，与 MiniMax 没有合作关系。** MiniMax H3 按《MiniMax H3 社区许可协议》提供，须遵守协议第 V 节和附件 A 的使用限制（协议不允许在欧盟、英国、韩国、美国使用），全文见 https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE ，镜像内另有副本 `/root/manlingshi-node/licenses/MiniMax-H3-LICENSE.txt`。漫灵师只在中国大陆提供 MiniMax H3。

## 快速开始
1. 创建实例时在"社区镜像"里选本镜像，推荐 RTX 5090 32G。
2. 开机后，在实例页复制"SSH指令"和"SSH密码"。
3. 打开漫灵师桌面版，用专业版账号登录。
4. 头像菜单 → 模型管理 → 开源模型，选 MiniMax H3 部署；"部署到哪里"选"租 AutoDL 云 GPU"，粘贴 SSH 指令和密码，点"连接并部署"。
5. 部署完成后回到漫灵师生成。实例按时长计费，不用时请关机。

本镜像开机后不运行任何服务。想看说明和许可文件，在 JupyterLab 里打开 `/root/manlingshi-node/www/index.html` 即可。

## 镜像里有什么
- 镜像版本：`0.1.0-b3fae4abf4c7`
- 基础镜像：PyTorch 2.12.1、Python 3.12、CUDA 13.0（Ubuntu 22.04）
- 漫灵师的部署器 `mls-node` 和节点代理 `mls-gpu-service`：不预装在镜像里，部署时由漫灵师桌面版传到实例上（专有软件，使用范围见 `/root/manlingshi-node/licenses/NOTICE-manlingshi.md`）
- 预装的 ComfyUI 0.47.0 和它的 Python 依赖：`/root/manlingshi-engine/`
- 本仓库的 clone：`/root/manlingshi-node`

## 开源组件与源码
各组件的版本和许可见 `/root/OPEN_SOURCE.md`。以编译后形式提供的 GPL 等组件（包括 PyAV 自带的 FFmpeg），对应源码按镜像版本放在 https://download.manlingshi.com/byo/autodl/0.1.0-b3fae4abf4c7/sources/index.html ，免费下载；也可以按漫灵师《源码获取说明》申请：https://www.manlingshi.com/legal/source-offer

## 这个仓库是什么
这个仓库只放社区镜像 `manlingshi-node-for-MiniMax-H3` 的说明、检查脚本和许可文件副本，镜像里的 `/root/manlingshi-node` 就是它的一份 clone。漫灵师的部署器 `mls-node` 和节点代理 `mls-gpu-service` 是专有软件，不在这个仓库里。

运行检查：`python3 /root/manlingshi-node/check_env.py`。它只读本机，不联网，不启动任何服务。

## 许可
本仓库里由武汉高真科技有限公司编写的脚本和文档按 Apache-2.0 提供，见 `LICENSE`。`licenses/` 里的第三方许可按各自原文。`NOTICE-manlingshi.md` 说明漫灵师两个专有组件的使用范围，不因放在本仓库而改按 Apache-2.0 提供。"漫灵师"名称和标识不在授权范围内。

## 联系
support@manlingshi.com

账号、订单等问题请发邮件，不要发在 GitHub Issues 里。
