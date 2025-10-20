# 预测工具 (Windows 可执行文件 + 最小 GUI)

本项目提供一个 Typer CLI 驱动的数字预测工具，支持用 PyInstaller 打包为 Windows x86_64 可执行文件，附带最小化的 Tkinter GUI。

功能概览:
- Typer CLI：命令 `predict`、`update-data`、`gui`。
- 最小 GUI：输入参数（N、λ、α、Top K、Seed、是否包含特别号），按钮“预测”、“导出”、“打开结果目录”、“更新数据”。
- 预测 API（ensemble scorer）：基于指数衰减的频次估计与平滑，输出候选排名与边际概率。
- 离线模式：默认使用内置示例数据；“更新数据”按钮用于尝试联网更新，否则回退离线数据并记录最后同步时间。
- 资源打包：config.yaml、默认模型权重、示例数据被作为资源打包，运行时通过 sys._MEIPASS 兼容 PyInstaller 的资源路径。

目录结构:
- predictor/
  - __main__.py：Typer CLI 入口
  - cli.py：命令定义
  - gui.py：Tkinter GUI
  - api.py, model.py：业务逻辑
  - resources.py：资源路径、用户数据目录、离线更新
  - data/sample_data.csv：示例数据
  - config.yaml, model_weights.json：默认配置与权重
- scripts/build_exe.ps1：Windows 下构建脚本
- predictor_cli_onefile.spec / predictor_cli_onedir.spec：PyInstaller spec 文件

安装依赖（开发环境）:
- Python 3.9+
- pip install typer[all] pyinstaller

命令行使用:
- 运行 CLI：
  - python -m predictor predict -n 10 -l 0.05 -a 0.1 -k 6 -s 42 --special/--no-special
  - python -m predictor update-data
  - python -m predictor gui  # 启动 GUI
- 导出结果：
  - 在 predict 命令后加上 -e csv 或 -e json，可将结果导出到用户数据目录（Windows 下 %APPDATA%\PredictorApp\results）。

Windows 使用说明（打包）:
1) 安装依赖：
   - Python 3.9+，安装 pip 包：`pip install -U pyinstaller typer[all]`
2) 使用脚本构建：
   - 打开 PowerShell，进入仓库根目录，执行：
     - `./scripts/build_exe.ps1`
   - 将生成：
     - dist/PredictorCLI.exe（单文件 onefile）
     - dist/PredictorCLI_dir/（单目录 onedir）
3) 运行：
   - 双击 PredictorCLI.exe 打开命令行模式，或在命令行中执行：
     - `PredictorCLI.exe predict ...`
     - `PredictorCLI.exe gui` 启动 GUI

离线模式与数据更新:
- 默认使用内置的示例数据 data/sample_data.csv。
- 点击 GUI 中的“更新数据”，或执行 `predictor update-data` 尝试从 config.yaml 的 `update_url` 拉取最新 CSV；
  若失败则回退到内置数据，并在用户数据目录写入 meta.json 记录离线状态与最后同步时间。

常见问题:
- GUI 在 Linux CI 环境不可用/报错：Tk 可能不可用；本项目的 GUI 冒烟测试会在检测到不可用时跳过。
- 打包后资源找不到：请确保使用了提供的 .spec 文件或 build_exe.ps1 中的 --add-data 参数；运行时通过 predictor.resources.resource_path 自动兼容 PyInstaller。
- 字体/显示异常：这是 Tkinter 在不同系统上的常见问题，通常不影响功能。

测试:
- 提供基本的冒烟测试：
  - CLI 与内部 API 结果一致性（parity）
  - 资源路径在非打包状态下可用
  - GUI 能创建窗口（若环境支持 Tk）

许可证: MIT
