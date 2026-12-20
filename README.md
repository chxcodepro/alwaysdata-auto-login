# alwaysdata 每月登录

每月 1 日 **03:17 UTC / 北京时间 11:17**，使用新的会话登录 alwaysdata 管理后台，随后访问管理首页确认登录态。支持在 GitHub Actions 手动运行，使用 Python 标准库，无需安装依赖。

## Google 授权账号：先设置 alwaysdata 密码

1. 打开 [alwaysdata 找回密码](https://admin.alwaysdata.com/password/lost/)，填写 Google 授权所用邮箱，通过邮件给 alwaysdata 设置独立密码。
2. 使用邮箱和新密码登录一次 [管理后台](https://admin.alwaysdata.com/login/)，确认可用。
3. 保留资料页中的 Google 绑定，之后仍可通过 Google 登录。

Actions 使用这里设置的 **alwaysdata 密码**。Google 密码与 Google Cookie 留在自己的浏览器中。

当前方案适用于邮箱密码登录、未启用 alwaysdata TOTP 验证且未限制登录 IP 的账号。开启 TOTP 或 IP 限制后，需同步调整登录脚本或运行环境。

## 配置 GitHub Actions

1. 点击 [Use this template](https://github.com/chxcodepro/alwaysdata-auto-login/generate)，创建自己的 **私有仓库**。也可将本项目上传到已有私有仓库，保留 `.github/workflows/` 和 `scripts/` 目录结构，并放在默认分支。
2. 在仓库 **Settings → Secrets and variables → Actions → New repository secret** 添加：

   | Secret | 值 |
   | --- | --- |
   | `ALWAYSDATA_EMAIL` | alwaysdata 登录邮箱 |
   | `ALWAYSDATA_PASSWORD` | 上面设置的 alwaysdata 独立密码 |

3. 打开 **Actions → Alwaysdata monthly login → Run workflow**，手动运行一次。
4. 打开运行结果，确认摘要显示「alwaysdata 登录成功」。之后每月自动执行。
5. 在 GitHub 的通知设置中启用 Actions 失败通知；失败时先查看日志，再手动重跑或进入后台处理。

脚本从登录页读取 CSRF 字段，提交邮箱和密码，并检查管理页上的退出链接。密码错误、验证页面和服务错误会令任务失败。日志及运行摘要仅记录结果与时间；会话 Cookie 只保留在本次进程内存中。

公开模板仓库的工作流保持停用。请在自己创建的仓库中配置 Secrets 并运行；若 Actions 页面提示工作流停用，点击 **Enable workflow** 后再运行。

## 运行注意

- alwaysdata 对新建不足一年的免费账号要求每 120 天进入管理后台；账号年龄 1–4 年为每 6 个月，4 年以上为每年。每月执行留有余量。
- 公开仓库连续 60 天无仓库活动时，GitHub 会停用定时工作流；推荐使用私有仓库。
- GitHub 定时执行可能延迟或被跳过，首次手动运行后仍需关注失败通知和 alwaysdata 的活跃提醒邮件。
- 后台登录接口依赖当前表单结构；页面或认证方式变化时需要更新脚本。

## 官方资料

- [alwaysdata 活跃期限与暂停规则](https://help.alwaysdata.com/en/docs/admin-billing/profile/suspension/)
- [alwaysdata 密码重置](https://help.alwaysdata.com/en/docs/admin-billing/profile/admin-access-loss/)
- [GitHub 仓库 Secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)
- [GitHub 定时工作流停用规则](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows)
- [GitHub 定时事件与调度限制](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)

## 友情链接

- [LINUX DO](https://linux.do/)

## 许可证

[MITNC-1.0](LICENSE)
