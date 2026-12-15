# should-i-clone 中文使用教程

刷到一个 GitHub 项目，先别急着 clone。它适合你吗？
should-i-clone 几秒给你结论：**0–100 分 + 能不能 clone + 原因 + 下一步**。
不用 AI Key、不用注册，纯 Python 标准库，中英文输出。

## 一、最简单：手机网页版（不用安装）

打开：<https://zaoqibushuijiao-ctrl.github.io/should-i-clone/>

1. 在输入框粘贴仓库名（`owner/repo`）或完整的 GitHub 链接；
2. 选择你的情况（五种画像，见下）；
3. 点「检查一下」，看分数、结论和警告。

只有手机、没有电脑时，用这个就够了。

## 二、命令行版安装

需要 Python 3.10 或更高版本，零第三方依赖。

```bash
git clone https://github.com/zaoqibushuijiao-ctrl/should-i-clone.git
cd should-i-clone
pip install -e .
```

先跑一个离线示例，确认装好了（不需要网络）：

```bash
should-i-clone --demo --lang zh
```

## 三、基本用法

```bash
# 检查一个仓库（中文输出）
should-i-clone psf/black --profile beginner --lang zh

# 也可以直接粘贴链接
should-i-clone https://github.com/psf/black --profile beginner --lang zh

# 英文输出
should-i-clone psf/black --profile developer --lang en
```

## 四、五种人群画像（--profile）

| 画像 | 适合谁 | 最看重什么 |
| --- | --- | --- |
| `beginner` | 新手 | 文档清楚、安装简单 |
| `iphone-only` | 只有手机、没有电脑 | 有没有网页版/托管版；没有基本跑不了，会重扣分 |
| `low-budget` | 预算有限 | API Key、付费计划、显卡要求都会额外扣分 |
| `developer` | 开发者 | 活跃度、受欢迎程度，能自己编译 |
| `ai-agent` | 交给 AI 助手安装 | 文档质量最重要 |

选最接近你真实情况的画像，结论才准。例如只有 iPhone 又预算有限，
优先用 `iphone-only`，再用 `low-budget` 复查一遍费用警告。

## 五、怎么看结果

- **分数**：0–100，越高越适合你当前画像。
- **结论**：`clone`（可以装）、`try-with-help`（找人/AI 帮忙再试）、
  `skip-for-now`（先跳过）。
- **五个维度**：受欢迎程度、维护活跃度、文档质量、安装难度、
  安全与隐形费用。
- **警告要认真看**：例如 README 让你 `curl ... | bash` 直接执行远程脚本、
  没有许可证、需要付费 API Key、需要 GPU/CUDA、仓库已归档等。
  分数再高，出现这类警告也要先确认再装。

## 六、输出格式（--format）

```bash
should-i-clone psf/black --profile beginner --lang zh --format text      # 默认，终端阅读
should-i-clone psf/black --profile beginner --lang zh --format markdown  # 粘贴到笔记/Issue
should-i-clone psf/black --profile beginner --lang zh --format json      # 给脚本或其他工具用
```

## 七、离线/批量复用：--from-json

把 GitHub API 返回的仓库信息存成 JSON 文件后，可以离线反复检查，
不消耗 API 次数：

```bash
should-i-clone --from-json repo.json --profile low-budget --lang zh
```

## 八、GitHub API 次数限制

未登录调用 GitHub 公开 API，每小时约 60 次请求，查多了会暂时被限流
（报 403）。两种解决办法：

1. 等一小时再查，或改用手机网页版；
2. 设置自己的 GitHub Token 提高上限（只读公开信息即可）：

```bash
export GITHUB_TOKEN=你的token
should-i-clone psf/black --profile beginner --lang zh
```

Token 只从环境变量读取，不会被写入任何文件，也不要把 Token 发给别人。

## 九、常见问题

**Q：分数高就一定能跑吗？**
不一定。分数是「适不适合你」的判断，不是保证能运行。安装前仍要看
README 的系统要求，尤其是操作系统、Python/Node 版本和硬件要求。

**Q：只有手机，为什么很多项目分数很低？**
因为大多数 GitHub 项目需要电脑环境。`iphone-only` 画像会重点检查
有没有网页版/托管版；没有的话，即使项目本身很好，对你也不实用。

**Q：判错了怎么办？**
欢迎提 Issue，附上仓库名、你用的画像、你觉得不对的地方。
真实判错案例是改进评分规则最好的材料。

**Q：需要付费吗？**
不需要。工具本身免费开源（MIT），也不调用任何付费 AI 服务。
它只会提醒你：被检查的项目可能要花钱。
