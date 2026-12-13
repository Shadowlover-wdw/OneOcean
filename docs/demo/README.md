# OneOcean UUV 在线演示

在线演示：https://nebulis-lab.github.io/OneOcean/demo/

本演示作为 [OneOcean 仓库](https://github.com/NEBULIS-Lab/OneOcean) 的一部分进行维护和部署。

本目录提供一个轻量、适合 GitHub Pages 的水下网页演示：

- `index.html`：交互式环境页面（UUV 控制 + 洋流 + 污染物目标）
- `tasks.html`：任务演示页面（按钮切换 + 第三人称跟随相机）
- `rov/`：公版 BlueROV2 Heavy 的管线巡检/螺旋升降回放页面（OneOcean 6DoF 仿真）
- `example/`：`index.html` 和 `tasks.html` 的截图

## 任务演示（tasks.html）

`tasks.html` 以与 `index.html` 相同的海洋环境风格展示六个代表性任务：

1. **任务 1 — 水面污染清理（多 UUV）**
   - 水面污染源以黄色桶表示，并带有可见的扩散效果。
   - 多个 UUV 从不同方向接近；每个 UUV 每次中和一个污染源，并显示净化效果。
   - 中和后扩散停止，污染源变色；UUV 继续执行，直到所有污染源都被清理。

   <img src="example/task1.png" width="720" />

2. **任务 2 — 水下污染提升（5 台 UUV）**
   - 海床附近的一个桶由四台 UUV 从前/后/左/右吸附，并从地形起伏处抬起。
   - 短暂离开地形后，第五台 UUV 从下方吸附，团队将桶抬升至水面。

   <img src="example/task2.png" width="720" />

3. **任务 3 — 鱼群保护/驱赶（8 台 UUV）**
   - 鱼群在近岸生成；八台 UUV 协同将鱼群驱赶至深海目标区域。
   - 进度按航线上的四个里程碑衡量。鱼群到达目标区域时任务结束。

   <img src="example/task3.png" width="720" />

4. **任务 4 — 区域扫描（3D 地形）**
   - 一台 UUV 在限定区域内执行割草机式扫描，并标记已扫描的网格。
   - 根据已扫描网格实时重建 3D 地形网格预览。

   <img src="example/task4.png" width="720" />

5. **任务 5 — 管线巡检（泄漏检测）**
   - 一台 UUV 沿管线路由航行，并检测航线上的三个泄漏点。
   - 检测到泄漏后，用红色标记/标签标出；设备视图面板显示巡检相机画面。

   <img src="example/task5.png" width="720" />

6. **任务 6 — 编队通行（6 台 UUV）**
   - 六台 UUV 以协同编队依次通过一系列门，并在洋流扰动下保持相对偏移。
   - 已通过的航点会变色以显示进度；编队通过最后一道门并在目标附近短暂保持队形即完成。

   <img src="example/task6.png" width="720" />
