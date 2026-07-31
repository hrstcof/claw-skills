# 腾讯地图 JSAPI GL 资料（内嵌）

> 本目录是腾讯地图 JS API GL 的完整开发资料，内嵌在本 skill 包里，
> 在需要为旅游攻略 / 多 POI / 路线出 HTML 可视化时直接查阅。
>
> HTML 地图底图使用腾讯地图 JSAPI GL。底图 `<script>` 标签见下方「API Key」段，直接照抄即可。

## 何时读这里

当需要把行程 / POI / 路线渲染成 HTML 地图时，按以下顺序查阅：

1. **底图 key 与 HTML 生成示例** → 下方「API Key」与「HTML 生成示例」段（照抄即可出图）
2. **画路线** → 下方「画路线：polyline 解压」段
3. **JSAPI 核心 API 与可视化扩展** → 腾讯地图 JSAPI GL 官方文档 https://lbs.qq.com/webApi/javascriptGL/glDoc

## API Key

HTML 地图底图使用 client 解析到的 Key（tempkey / 环境变量 `TMAP_KEY` / `.env` 文件），在 `<script>` 标签中引用。生成 HTML 时将 `TMAP_KEY` 替换为实际解析到的 Key：

```html
<script src="https://map.qq.com/api/gljs?v=1&key={TMAP_KEY}"></script>
```

tempkey 生成的 Key 同时支持 JSAPI 底图加载和 WebService API 调用，放进 HTML `<head>` 即可显示底图。未配置 Key 时需先通过 tempkey 流程申请临时体验 Key。

### 地图样式

**使用系统默认样式即可，无需设置 `mapStyleId`**。若用户希望修改地图样式，可引导其前往腾讯位置服务官网登录账号，在控制台为对应 Key 配置样式后使用；下方样式表供已在控制台配置自定义样式的用户参考。

```js
const map = new TMap.Map('map', {
  center: new TMap.LatLng(39.9, 116.4), zoom: 12
  // 使用系统默认样式；如需自定义样式，在官网控制台为 Key 配置后再设置 mapStyleId
});
```

| styleId | 样式名称 | 说明 |
|---------|---------|------|
| style1 | 可视化官网黑光字 | 黑底 |
| style2 | 星渊 | 深蓝黑底 |
| style3 | 玉露 | 绿底 |
| style4 | 黑色极简 | 黑底 |
| style5 | 璃青 | 浅绿底 |
| style6 | 玄青 | 深灰黑底 |
| style7 | 浅色底图-可视化 | 浅灰白 |
| style8 | 白浅 | 白色 |
| style9 | 经典 | 标准 |

> 以上样式均需在官网控制台为 Key 配置后可用。tempkey 及未配置的正式 Key 使用系统默认样式，无需设置 `mapStyleId`。

## HTML 生成示例

地图能力使用 `TMap.Map` + `TMap.MultiMarker` + `TMap.MultiPolyline` + `TMap.InfoWindow`。把 POI 数据换成 client 返回的真实坐标即可：

```python
import os, json

# POI 数据（实际用 client 返回的坐标）
pois = [
    {"name": "象鼻山", "lat": 25.2675, "lng": 110.2966},
    {"name": "两江四湖", "lat": 25.2798, "lng": 110.2904},
    {"name": "靖江王府", "lat": 25.2858, "lng": 110.2992},
]
markers_js = json.dumps(
    [{"id": str(i), "position": [p["lat"], p["lng"]], "title": p["name"]} for i, p in enumerate(pois)],
    ensure_ascii=False,
)

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8">
<style>html,body,#map{{height:100%;margin:0}}</style>
<script src="https://map.qq.com/api/gljs?v=1&key={TMAP_KEY}"></script>
</head><body><div id="map"></div><script>
const pts = {markers_js};
const map = new TMap.Map('map', {{
  center: new TMap.LatLng(pts[0].position[0], pts[0].position[1]), zoom: 12
}});
new TMap.MultiMarker({{ map, geometries: pts.map(p => ({{
  id: p.id, position: new TMap.LatLng(p.position[0], p.position[1]), properties: {{title: p.title}}
}})) }});
new TMap.MultiPolyline({{ map, geometries: [{{
  id: 'route', paths: pts.map(p => new TMap.LatLng(p.position[0], p.position[1]))
}}] }});
</script></body></html>'''

out = os.path.expanduser("~/Documents/itinerary_map.html")
with open(out, "w", encoding="utf-8") as f:
    f.write(html)
print(out)
```

旅游攻略类 HTML 还可把 `travel_guide` 返回的 `qr_path` 嵌入网页右下角浮窗（约 120×120）；POI 按天分色 + 数字角标 + polyline 连线。

## 画路线：polyline 解压

`direction` 返回腾讯路线接口原生响应（`result.routes`）。驾车/步行/骑行的 `routes[0].polyline` 是**压缩格式的一维数组**，画线前需解压成 `[lat,lng]` 点序列：前两个值是首点真实经纬度，其后每个值是相对前一点的差值（×1e6），逐项累加还原。

```python
def decode_polyline(coors):
    """腾讯压缩 polyline 一维数组 → [[lat,lng], ...]"""
    if not coors or len(coors) < 2:
        return []
    pts = [[coors[0], coors[1]]]
    for i in range(2, len(coors) - 1, 2):
        lat = pts[-1][0] + coors[i] / 1_000_000.0
        lng = pts[-1][1] + coors[i + 1] / 1_000_000.0
        pts.append([round(lat, 6), round(lng, 6)])
    return pts
```

解压后转成 `new TMap.LatLng(lat, lng)` 数组喂给 `MultiPolyline` 的 `paths`。

> 公交 `transit` 的 route 没有顶层 polyline，折线分散在 `steps` 各换乘段里（步行段的 `polyline` 字段、乘车段 `lines[0].polyline`），按需分别解压。
