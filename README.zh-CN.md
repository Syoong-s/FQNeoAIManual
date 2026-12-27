# CFQManual

[English](README.md) · [Skill 入口](skills/CFQManual/SKILL.md) · [变更记录](CHANGELOG.md)

手册 **1.6.0** 对应 [Fourier Quad Pipeline Neo v1.5.11](https://github.com/Syoong-s/Fourier_Quad_Pipeline_Neo/tree/v1.5.11)（本地名 `Fourier_Quad_Cpp`，提交 `0e74f28`）。手册和程序独立编号。

入口一页列出六个流程、十个数值阶段、主要产物和源码位置。通常看一页就能定位问题。查询单个参数时，工具直接返回出厂默认值、是否需要重编译、C++ 声明、生效条件和对应短页。无需联网或安装 C++ 程序。判断某次运行的实际值还要核对该次构建和 INI。

## 选择一种安装方式

| 包 | 使用方式 |
|---|---|
| `CFQManual-plugin-1.6.0.zip` 或 `.tar.gz` | 解压完整的插件目录。Codex 和 Claude 插件名仍为 `CFQManual`，在 Codex 中用 `$CFQManual` 调用。 |
| `cfq-manual-1.6.0.zip` | 对要求小写标识的通用客户端，把压缩包里的 `cfq-manual/` 目录放进客户端的 skills 目录。支持显式调用时用 `$cfq-manual`。 |

两个包共用同一套内容，不需要重复安装。插件不安装钩子。使用解压后的插件时，Codex 依次执行 `codex plugin marketplace add /path/to/CFQManual-plugin-1.6.0` 和 `codex plugin add CFQManual@CFQManual-plugin`。Claude Code 可用 `claude --plugin-dir /path/to/CFQManual-plugin-1.6.0`。插件市场仓库是 `Syoong-s/FQNeoAIManual`。

## 按需查询

在 [skill 目录](skills/CFQManual) 下执行。工具只依赖 Python 3.8+ 标准库，本地验证使用 3.12.13，无需编译。

```sh
python3 scripts/lookup.py NstampType projected_sigma_tau
python3 scripts/lookup.py chi2_thresh
python3 scripts/lookup.py --stages 3 4 5
python3 scripts/lookup.py --decode 667
```

例如 `chi2_thresh` 会同时列出合表和 FD 的两个阈值。若只查 FD，写 `FDConfig::chi2_thresh`。没有 Python 时，可以在 [参数表](skills/CFQManual/references/parameters.tsv) 里按行检索。表中分别标记 INI、需重编译、派生值、固定字段和未使用的声明。

部署方法见[短页](skills/CFQManual/references/deploy.md)。独立作业模板使用 Bash 5、Apptainer、配套 SIF 和支持 PMI2 的 Slurm。本地测试环境为 Bash 5.3.9、Apptainer 1.5.3。按站点修改资源请求，在 INI 中使用 `/input` 和 `/output`，然后可从 skill 目录提交 `sbatch templates/runner/direct-pipeline.slurm.example /shared/fq.sif /shared/cpp_Standard /shared/run.ini /shared/input /shared/output`。

## 更新和检查

在手册仓库根目录执行。本地和 Linux 集群使用同一组命令。

```sh
python3 -B tests/check_manual.py
python3 -B tests/check_manual.py --cpp-standard ../Fourier_Quad_Cpp/cpp_Standard
python3 tools/pack_skill.py cfq-manual.zip
```

第一条验证查询、阶段组合和独立安装包。第二条还会对照 C++ 示例 INI、原生解析器、头文件符号和字面默认值。升级时仍需从源码核对派生表达式和实际行为。第三条生成独立 ZIP，若文件已存在会停止。

维护说明书只需编辑 `skills/CFQManual/`。独立包自动调整调用名。推送与两份插件版本一致的 `v*` 标签后，[发布工作流](.github/workflows/release.yml) 会检查内容、打包两种格式并生成 SHA256 校验文件。

[MIT 许可证](LICENSE)
