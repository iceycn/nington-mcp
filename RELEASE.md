# 发布计划

当前版本：`0.1.1`

## Unreleased

- 说明改为：宁盾 MCP 独立运行；Cisco VPN 只是可选联动

## 0.1.1

文档更新，同步到 PyPI。

- 写明宁盾 MCP 是独立服务，可以单独生成动态码
- Cisco VPN 改为可选联动
- 标签：`v0.1.1`

## 0.1.0

首次公开发布到 PyPI。

- 提供 MCP 工具 `nington_generate_totp`
- 用宁盾激活码生成当前 6 位动态码（crypto:2 / SM3）
- 支持环境变量 `NINGTON_ACTIVATION_CODE` 和调用参数 `activation_code`
- 安装方式：`pip install nington-mcp` 或 `uvx nington-mcp`
- 标签：`v0.1.0`

发布步骤：

1. 运行 `pytest`
2. 确认 `pyproject.toml` 中的版本号
3. `python -m build`
4. `twine check dist/*`
5. 先上传 TestPyPI，再上传 PyPI
6. 提交 README 和本文件
7. 打标签 `v0.1.0` 并推送到 `iceycn/nington-mcp`
8. 用 `pip install nington-mcp==0.1.0` 验证能装上

## 后续版本

- 修缺陷时升补丁号，例如 `0.1.1`
- 增加工具或返回字段时升次版本号，例如 `0.2.0`
- 每次发布都更新本文件、打对应标签，并上传 PyPI
- 已发布到 PyPI 的版本号不能重复使用
