# 致谢与参考资料

本目录下的设计文档与架构讲解基于以下优秀的教学资源与开源项目：

## 主要参考

1. **Claude Code 官方设计思路**
   - 来源：Anthropic 官方 Claude Code 项目
   - 核心贡献：Agent Loop、上下文压缩、权限控制等基础理论

2. **《How Claude Code Works》**
   - 原作者：[源码讲解项目](https://github.com/Windy3f3f3f3f/how-claude-code-works)
   - 核心贡献：源码级架构解析

3. **Model Context Protocol (MCP) 标准**
   - 来源：Anthropic 官方 MCP 规范
   - 核心贡献：工具路由与扩展机制设计

## 本项目的创新与扩展

本仓库基于上述理论体系进行了以下**原创工程实现**：

### 🔧 自研功能
- **Python 全栈实现** (`python/mini_claude/`)：将 TypeScript 架构移植到 Python，适配本地开发流程
- **自定义 Skill 系统** (`.claude/skills/jsonaudit/`)：扩展了 Skill 框架，支持 JSON 审计工作流
- **MCP 工具集成** (`test/mcp-server.cjs`)：实现了 JSON 提取、路由等外部工具接入
- **权限隔离规则引擎** (`.claude/settings.json`)：多层次的权限管理与审批流程

### 📚 文档价值
- 本目录下的 `.md` 文件是对上述开源项目的**深度学习笔记**
- 推荐阅读 `00-introduction.md` 了解整体框架，再查阅特定主题文档

## 许可证

原始参考资料的许可证各自独立。本项目的创新代码采用 **MIT License**，具体见项目根目录 `LICENSE` 文件。

---

**开发者致敬**：感谢所有开源贡献者的无私分享。站在巨人的肩膀上，我们才能看得更远。

