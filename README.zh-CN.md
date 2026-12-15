# should-i-clone（这个项目适合我吗）

**在 X、抖音上刷到一个 GitHub 项目，先别急着 clone——它适合你吗？**

Star 多不等于你能跑：你可能只有手机、是新手、预算有限，
或者这个"免费"工具其实要付费 API Key 和显卡。

should-i-clone 几秒给你结论：0-100 分 + 能不能 clone + 原因 + 下一步。
不用 AI Key、不用注册、纯 Python 标准库，中英文输出。

    should-i-clone psf/black --profile beginner --lang zh
    should-i-clone owner/repo --profile iphone-only --lang zh

## 五种人群画像

- beginner 新手：文档和安装简单最重要
- iphone-only 只有手机：没有网页版基本跑不了
- low-budget 预算有限：API Key、付费、显卡要求都会扣分
- developer 开发者：能自己编译，看重活跃度和受欢迎程度
- ai-agent 交给 AI 助手装：文档质量最重要

## 检查什么

受欢迎程度、维护活跃度、文档质量、安装难度、安全与隐形费用
（curl 直接执行远程脚本、无许可证、API Key、GPU、付费计划）。

## 安装

    git clone <this-repo> && cd should-i-clone && pip install -e .
    should-i-clone --demo --lang zh

Python 3.10+，零依赖。未登录 GitHub API 每小时约 60 次请求，
设 GITHUB_TOKEN 可提高上限。

## 路线图

双仓库对比、批量检查收藏列表、手机网页版、更多信号、MCP 服务。

欢迎 Issue 和 PR，见 CONTRIBUTING.md。MIT 许可证。

📖 详细中文教程（手机网页版、五种画像、结果解读、常见问题）：[TUTORIAL.zh-CN.md](TUTORIAL.zh-CN.md)
