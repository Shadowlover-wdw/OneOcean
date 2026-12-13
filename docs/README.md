# 网页文档

`docs/` 包含由 GitHub Pages 提供的公开网站源码。平台浏览器页面会加载预先导出的静态数据集样本，并在浏览器中过滤展示。

- `index.html`：论文和公开发布的主项目网站。
- `platform/index.html`：平台/数据使用页面，包含一个用于轻量洋流场子集的静态 GitHub Pages 浏览器。
- `demo/`：集成交互式演示、任务演示和六任务概览。
- `oneocean_appendix.pdf`：附录的独立副本，保留用于已有链接。
- `oneocean_paper.pdf`：双栏 arXiv 版本，包含蓝色参考文献/URL 链接、占据一栏的摘要框、Project/Code/Demo/Hugging Face 图标，以及完整的原始附录和扩展附录。
- `static/`：网站资源（logo、复制的论文图、演示媒体、CSS、JavaScript，以及 `static/data/` 下导出的网页数据子集）。

本地预览：

```bash
cd docs
python -m http.server 8000
```

从本地 `combined_environment.nc` 重新构建平台浏览器数据集：

```bash
python tools/export_platform_web_data.py \
  --input /path/to/combined_environment.nc
```

## 部署

仓库发布在 https://nebulis-lab.github.io/OneOcean/。
项目主页、平台指南（`platform/`）和演示（`demo/`）由 `.github/workflows/pages.yml` 在推送到 `main` 时从 `docs/` 一起部署。
在仓库 Settings → Pages 中选择 **GitHub Actions** 作为来源。
论文 PDF 包含完整的 arXiv 稿件；独立附录包含相同的补充章节。

已发布入口：

- [项目网站](https://nebulis-lab.github.io/OneOcean/)
- [平台指南](https://nebulis-lab.github.io/OneOcean/platform/)
- [交互式演示](https://nebulis-lab.github.io/OneOcean/demo/)
- [任务演示](https://nebulis-lab.github.io/OneOcean/demo/tasks.html)
- [论文](https://nebulis-lab.github.io/OneOcean/oneocean_paper.pdf)
- [补充附录](https://nebulis-lab.github.io/OneOcean/oneocean_appendix.pdf)

演示、截图和任务页面直接维护在本仓库的 `docs/demo/` 中。
