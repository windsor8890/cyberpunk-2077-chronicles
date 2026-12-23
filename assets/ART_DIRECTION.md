# 《赛博朋克2077》正宗美术重绘规范与提示词全案（ART DIRECTION）

> **状态**：已升级为 **60 幅全彩图版方案**（`1` 封面 + `58` 正文专题与小节原创插画 + `1` 附录 3×3 总览拼图 = **60 幅 PNG**；2026-12-22 增补米丝蒂天台 `2.1a`、夜之城监狱 `6.5b`，并重绘升级 `1.4` 核爆与 `8.3` 四大美学风格四联图）  
> **实时清单与提示词唯一真源**：[subsection_manifest.json](./subsection_manifest.json)（同步与排版脚本见 [sync_illustrations.py](../scripts/sync_illustrations.py)）  
> **对标基准**：CD PROJEKT RED《赛博朋克2077》（*Cyberpunk 2077*）及《往日之影》（*Phantom Liberty*）游戏实机美术、官方设定集《*The World of Cyberpunk 2077*》  
> **说明**：下方第三节保留首批 11 幅基础母版提示词作风格基准；其余 47 个新增正文小节的分镜、光影配比、目标文件名与英文提示词均已锁定写入 [subsection_manifest.json](./subsection_manifest.json)，并按每轮 ~10 幅 / 约 5 小时配额周期自动接力生成。

---

## 一、第一版插画风格偏离复盘（禁止清单）

第一版 14 幅图版已于 2026-12-19 全部撤下。复盘偏离根因，新版重绘**必须严禁以下问题**：

1. **禁止“纯《银翼杀手》式黑雨夜滤镜”**：2077 的核心标志是**南加州的烈日暴晒、工业雾霾黄昏与高饱和艳俗霓虹夜景并存**，绝不能把所有章节压成潮湿、阴沉、灰青黑曜石的暴雨夜。
2. **禁止“漫天飞车的高架交通”**：在 2077 设定中，浮空车（AV）是企业高管、创伤小组（Trauma Team）与极少数特权阶层的专属载具，天空绝不会挤满密密麻麻的飞行汽车；普通街区地面交通以 **80 年代复古楔形跑车、硬朗改装肌肉车、方正厢式货车、红白超级机车** 与高架 **NCART 单轨列车** 为主。
3. **禁止错位的奇幻/废土/其他 IP 元素**：
   - 义体诊所不是“阴暗地下防毒面具瘟疫医生实验室”，而是维克多（Viktor Vektor）风格的**干净明亮工业风（白/黄/灰金属）**义体椅与医疗监视器空间。
   - 黑墙（The Blackwall）绝不是“冰蓝玻璃墙后面站着两个暗黑奇幻恶魔机器人”，而是**纯黑数字虚空中的血红像素点云粒子、六边形波形矩阵与扫描线故障墙**。
   - “新媚俗主义（Neokitsch）”不是“古罗马白色长袍与中世纪黄金盔甲”，而是北橡区（North Oak）名流的**前卫高定剪裁、哑光白/黑丝绸配精密镀金面部义体刻线、亚克力与精致仿生铬件**。
   - 塔罗牌不是“发着微光的廉价奇幻魔法卡牌”，而是游戏内 **Jakub Rebelka 风格**的**粗砺混凝土墙面表现主义故障涂鸦壁画**。
   - 城市安保/全身改造不是《战锤》或《光环》风圆滚奇幻重甲，而是锐利棱角、工业涂装、裸露液压连杆与传感器阵列的真实系军用机械结构。

---

## 二、正宗《赛博朋克2077》视觉圣经

### 1. 标志色板（Signature Palette）

| 色名 | Hex 参考 | 适用场景与比例 |
| --- | --- | --- |
| **赛博黄（Cyber Yellow）** | `#FCEE0A` | 主视觉点缀、工业涂装、警示条纹、封面与街头高对比焦点 |
| **电青（Electric Cyan）** | `#00F0FF` | 赛博空间友方线框、全息界面、街景冷光反打 |
| **霓虹洋红 / 绯红（Neon Crimson）** | `#FF003C` | 黑墙点云、荒坂企业红、日本城/歌舞伎霓虹主光 |
| **加州烈日灰白与雾霾橙** | `#D8CFC2` / `#E08E45` | 白昼城市街道、恶土荒漠、太平洲/狗镇日景、黄昏天际线 |
| **荒坂碳纤哑黑与暖木** | `#181A1F` / `#5C3B28` | 绀碧大厦/荒坂塔中庭、新军国主义高端建筑内饰 |

### 2. 多元光影节奏分配（打破单调黑夜）

- **正午加州烈日**：第三卷（夜之城折叠街区与狗镇）、第五卷（南加州恶土公路）
- **黄金落日与雾霾黄昏**：封面（日落入夜蓝调时刻）、第一卷（2023 血橙白昼尘暴）、第四卷（绀碧大厦暮色高空）、第九卷（暮光混凝土涂鸦墙）
- **高饱和艳俗霓虹夜**：第八卷（赛博黄/洋红/电青街景与全息锦鲤）
- **硬朗白昼/太空强对比**：第二卷（近地轨道硬科幻写实阳光面）
- **干净明亮工业室内光**：第七卷（棚拍/街景四联服饰设定图）、第十卷（百叶窗斜阳照耀的明亮白黄义体与桌游工作室）
- **纯黑虚空点云光**：第六卷（红黑点云矩阵黑墙 + 电蓝点云黑客线框）

### 3. 全案统一禁用指令（每条提示词末尾必附）

```text
No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

---

## 三、11 幅配额安全全案重绘清单与锁定提示词

> **配额控制说明**：将总数精简至 **11 幅**（1 幅封面 + 10 卷各 1 幅），单周期即可稳定完整生成，避免触发 HTTP 429 配额中断。生成完成后统一用 Python `PIL` 转为标准 `.png` 写入 `assets/images/`，再执行 `python3 scripts/build_compendium.py` 自动完成封面嵌入、路径重写与全量图片校验。

### 00 · 全书封面：`00-cover-night-city-2077.png`
- **嵌入位置**：`README.md` 顶部 & `Cyberpunk-2077-Worldbuilding-Complete.md` 顶部（由脚本自动嵌入）
- **光影时段**：黄金黄昏入夜（Golden Hour transitioning to Vibrant Neon Dusk）
- **图注模板**：`*封面：2077 年加州黄金黄昏下的夜之城（Night City）——棕榈树大道、80 年代复古楔形跑车、NCART 高架单轨、游弋空中的红色全息锦鲤与黑红碳纤荒坂巨塔共同勾勒出原汁原味的黑暗未来。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 game key art and The World of Cyberpunk 2077 official artbook cover illustration, cinematic 16:9 widescreen, sharp hyper-detailed painterly realism with vibrant saturated colors. California golden-hour sunset melting into electric neon dusk over Night City: palm-tree-lined boulevard in foreground with a sleek retro-80s matte-yellow and black wedge-shaped sports car and a single red cyberbike parked by bright yellow safety curbs; elevated brutalist concrete NCART monorail crossing mid-ground; monumental sharp black-and-crimson monolithic corporate megatower rising into warm smoggy amber clouds while giant translucent crimson-orange holographic koi fish swim peacefully high between skyscraper canyons; only one lone sleek white-and-red corporate AV shuttle far in the distance. Signature palette of cyber yellow (#FCEE0A), electric cyan (#00F0FF), neon crimson (#FF003C), and warm California smog gold. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 01 · 第一卷：`01-vol01-red-skies-2023.png`
- **嵌入位置**：`chapters/01-era-and-chronology.md` 卷首（H1 与导语引用之间）
- **光影时段**：白昼血橙尘霾强光（Daylight Blood-Orange Particulate Haze）
- **图注模板**：`*图 1-1：红潮时代（Time of the Red）——2023 年 8 月 20 日荒坂塔战术核爆后，烈日穿过红色平流层烟尘洒在断塔残骸与集装箱重建聚落之上，勾勒出粗粝求生的战后时代底色。*`
- **英文提示词**：
```text
Authentic Cyberpunk RED and Cyberpunk 2077 official artbook concept illustration, cinematic 16:9 widescreen, crisp painterly realism with bold graphic contrast. Daylight view during the Time of the Red after the 2023 corporate holocaust: harsh pale sunlight filtered through thick vivid blood-orange and burnt-amber stratospheric dust haze, illuminating the sheared concrete-and-steel skeleton of a bombed brutalist corporate tower rising above cracked highways, rusted yellow industrial cranes, dusty palm trees, and bright painted modular shipping-container settlements stacked along a bustling makeshift overpass with tiny worker silhouettes wearing industrial hardhats. Raw post-war California warmth mixed with rust orange, dusty concrete grey, and stark safety-yellow accents—not a dark rainy night. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 02 · 第二卷：`02-vol02-orbital-crystal-palace.png`
- **嵌入位置**：`chapters/02-global-geopolitics-and-orbit.md` 卷首
- **光影时段**：太空硬光强烈明暗对比（Crisp Hard-Sci-Fi Orbital Daylight）
- **图注模板**：`*图 2-1：近地轨道与水晶宫（The Crystal Palace）——强阳光照耀下的硬科幻白金环形空间站悬浮在地球昼夜交界线之上，远处可见月球第谷殖民地反光点阵，呈现地外秩序对地面旧霸权的俯瞰。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 official artbook hard-sci-fi orbital illustration, cinematic 16:9 widescreen, ultra-crisp industrial aerospace realism with clean stark lighting. High-contrast sunlight slicing across a sleek gleaming white, matte-black, and gold-accented rotating wheel-shaped luxury space station (Crystal Palace style) in low Earth orbit, crisp angular trusswork, glass resort arcades glowing subtly warm inside, industrial docking ring with two boxy realistic orbital passenger shuttles; beneath curves Earth's vivid cobalt-blue sunlit Pacific coastline transitioning across a sharp terminator into golden-cyan glowing European city webs, while a small sharp crescent Moon showing faint geometric lunar colony grids hangs in jet-black space. Clean aerospace aesthetic with subtle cyber yellow and cyan telemetry beacon dots. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 03 · 第三卷：`03-vol03-night-city-dogtown-daylight.png`
- **嵌入位置**：`chapters/03-night-city-geography.md` 卷首
- **光影时段**：南加州正午烈日强光（Bright Sun-Bleached Southern California Noon）
- **图注模板**：`*图 3-1：烈日下的折叠都市与狗镇飞地——暴晒在明晃加州阳光下的层叠水泥巨构建筑、高耸棕榈树、色彩斑斓的塑料棚屋与远处半塌穹顶体育场及隔离高墙，还原夜之城最真实的昼间质感。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 Phantom Liberty in-game screenshot style concept illustration, cinematic 16:9 widescreen, crisp painterly photorealism under blazing bright Southern California midday sun and pale dusty turquoise sky. Wide street-level-to-elevated view spanning stratified Night City concrete megabuildings painted with faded yellow, teal, and coral geometric stripe accents, tall sunlit palm trees lining cracked asphalt, stacked colorful tarp awnings and yellow plastic street barriers, retro boxy 80s compact cars and utility trucks on the road below; in the sun-bleached background rise the massive fortified concrete perimeter wall, crumbling unfinished glass resort skyscraper, and half-collapsed steel-ribbed domed stadium of Dogtown guarded by a single matte-olive tactical armored truck. Harsh sunlit realism, sharp shadows, dusty haze—strictly bright daylight. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 04 · 第四卷：`04-vol04-arasaka-konpeki-atrium.png`
- **嵌入位置**：`chapters/04-megacorporations-and-institutions.md` 卷首
- **光影时段**：干净明亮的暮色高空内饰（Clean Minimalist Luxury Interior at Amber Dusk）
- **图注模板**：`*图 4-1：资本主权与新军国主义殿堂——参考绀碧大厦与荒坂塔的锐利几何美学，黑红碳纤立柱、浅色温润木饰面与玻璃温室中的真实黑松盆景交映，窗外暮色仅悬停一架白红工业风武装浮空车。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 Arasaka and Konpeki Plaza architectural concept art, cinematic 16:9 widescreen, ultra-clean minimalist neo-militarist luxury realism. Monumental corporate penthouse atrium overlooking a sun-setting warm amber-and-pink coastal skyline: sharp faceted matte-black carbon-fiber pillars, glowing recessed thin crimson-red accent light strips, polished dark granite floors contrasting with sleek warm cedar-wood slat walls and golden brass trim; at the center stands a living sculpted Japanese black pine tree rooted in minimalist white gravel inside a sleek glass-walled planter—no holograms, real botanical luxury. Crisp tailored executive silhouettes in sharp black-and-red corporate suits stand beside soaring floor-to-ceiling glass; outside hangs strictly ONE solitary angular white-and-crimson tactical corporate AV shuttle hovering silently in the hazy sunset sky. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 05 · 第五卷：`05-vol05-badlands-nomad-daylight.png`
- **嵌入位置**：`chapters/05-gangs-nomads-and-underworld.md` 卷首
- **光影时段**：炙热蓝天沙漠红尘正午（Blazing Clear Blue-Sky Desert Afternoon）
- **图注模板**：`*图 5-1：恶土公路与流浪者车队——耀眼蓝天与扬起的红土尘柱之下，外露管线与防滚架的 80 年代复古改装肌肉车驰骋荒漠，远景是巨型反光发电阵列、白色生物技术蛋白农场与微弱海雾中的都市轮廓。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 Badlands concept art and in-game aesthetic, cinematic 16:9 widescreen, crisp sun-drenched photorealistic illustration. Scorching afternoon under a vivid bright pale-blue California desert sky with wispy clouds: jagged rocky red-ochre mesas, Joshua trees, and cracked dusty highway where a fierce convoy of authentic retro-80s nomad muscle cars and lifted utility pickups—covered in bolted matte-black armor panels, external braided coolant hoses, whip antennas, roof racks, and rusted amber light bars—roars forward kicking up thick golden sunlit dust plumes. Across the distant shimmering valley stretch gleaming white solar-mirror receiver towers, industrial wind turbines, endless white modular greenhouse domes of a corporate protein farm, and the faint sunlit silhouette of a distant megacity behind heat haze. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 06 · 第六卷：`06-vol06-blackwall-pointcloud.png`
- **嵌入位置**：`chapters/06-technology-cyberware-and-net.md` 卷首
- **光影时段**：纯黑虚空点云与故障脉冲（Pure Pitch-Black Cyberspace Void with Glowing Point-Cloud Energy）
- **图注模板**：`*图 6-1：黑墙（The Blackwall）真实赛博空间形态——纯黑虚空中由亿万血红像素点云、六边形数字波纹与水平故障扫描线筑成的无垠隔离墙，墙前悬浮着由电蓝与品红点云构成的脆弱黑客意识剪影。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 in-game cyberspace and Blackwall visual style concept art, cinematic 16:9 widescreen, minimalist terrifying digital abstraction. Inside an infinite pitch-black obsidian void stripped of any physical architecture stands a colossal vertical horizon wall composed entirely of dense glowing crimson-red (#FF003C) voxel point-cloud particles, undulating geometric hexagonal interference ripples, sharp horizontal chromatic-aberration scanlines, and violent blinding scarlet data-glitch static arcs tearing across the surface—NO humanoid robots, NO monsters, NO demons, purely abstract sinister mathematical data storm. Floating dwarfed before the wall is a delicate stylized human netrunner silhouette rendered entirely out of translucent electric-cyan (#00F0FF) wireframe contours and faint drifting magenta point-cloud specks trailing digital threads into the dark floor grid. Exact Cyberpunk 2077 Mikoshi/Blackwall aesthetic. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 07 · 第七卷：`07-vol07-four-styles-authentic.png`
- **嵌入位置**：`chapters/07-society-economy-and-culture.md` `## 7.3 四大美学风格` 标题下
- **光影时段**：四格独立精准布光（Authentic Game Character Lookbook Quartet）
- **图注模板**：`*图 7-1：正宗 2077 四大美学风格四联视觉志——自左至右精准对应**熵增主义（Entropism）**粗砺工装实用主义、**媚俗主义（Kitsch）**高饱和赛博黄与电青洋红霓虹潮牌、**新军国主义（Neomilitarism）**荒坂式锐利黑红碳纤西装，以及**新媚俗主义（Neokitsch）**北橡区高定白丝剪裁与精密镀金面部义体线。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 official lorebook four-style fashion showcase illustration, cinematic 16:9 widescreen, clean four-panel vertical split separated by razor-thin matte-black dividers, crisp game-accurate concept art character rendering (stylized fictional profiles/three-quarter busts, waist-up, no celebrities). Panel 1 (leftmost, ENTROPISM): bright dusty daylight alley backdrop, rugged survivor wearing mismatched faded olive utilitarian canvas jumpsuit, duct-taped tool vest, boxy heavy industrial wrist monitor, practical mismatched cybernetic prosthetic hand. Panel 2 (second, KITSCH): vivid neon-lit street arcade backdrop, energetic young street punk wearing glossy cyber-yellow (#FCEE0A) cropped vinyl bomber jacket with glowing high cyan-lit samurai-style collar, bright magenta-and-teal retro-80s sporty visor, colorful translucent neon-pink acrylic accessories and playful patterned synthetic skin panels. Panel 3 (third, NEOMILITARISM): clean sleek corporate concrete lobby backdrop, sharp austere corporate agent in razor-tailored matte-black ballistic blazer with angular carbon-fiber shoulder seams, thin crimson-red collar piping, minimal sleek chrome jaw seam lines. Panel 4 (rightmost, NEOKITSCH): bright sunlit white-marble and brass luxury penthouse backdrop, avant-garde ultra-wealthy socialite wearing sculptural ivory-white high-fashion asymmetrical silk suit with bold metallic sapphire-blue glossy synthetic skin arm and delicate geometric 24k gold facial cyberware inlay lines—modern high-fashion luxury, zero medieval or Roman armor. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 08 · 第八卷：`08-vol08-night-city-street-legends.png`
- **嵌入位置**：`chapters/08-key-figures-and-factions.md` 卷首
- **光影时段**：高饱和艳俗霓虹夜景（Vibrant High-Saturation Night City Neon）
- **图注模板**：`*图 8-1：霓虹街头的跨时代传奇原型——高饱和赛博黄、电青与洋红映亮的都市干道上，复古楔形跑车与红黑超级机车停驻路旁，发光高领夹克雇佣兵与黑客背影凝望远处高空游弋的巨型全息锦鲤，呈现 2077 独有的明艳喧嚣夜景。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 vibrant night-city street scene concept art, cinematic 16:9 widescreen, rich crisp painterly realism with bold saturated glowing colors (NOT bleak grey rain). Bustling lively boulevard at night bathed in dazzling cyber yellow (#FCEE0A), electric cyan (#00F0FF), and vibrant neon magenta (#FF003C) architectural lighting reflecting softly off dry-to-slightly-damp asphalt; parked curbside are an iconic sleek crimson-red retro-futuristic street sportbike and a low wide angular matte-black retro-80s wedge muscle car with glowing yellow tail-bars. Three distinct stylized archetype figures stand in natural three-quarter rear silhouettes by the guardrail looking toward soaring colorful towers: a solo mercenary in a cropped jacket with glowing amber-lit upturned collar, a nimble netrunner with neat cyan optical neck cables, and a stylish rocker sporting a sleek silver cybernetic left arm with slung angular electric guitar. Far overhead between towering skyscrapers glides a giant shimmering crimson-and-gold holographic koi fish. Energetic, colorful, unmistakably Cyberpunk 2077. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 09 · 第九卷：`09-vol09-tarot-graffiti-wall.png`
- **嵌入位置**：`chapters/09-main-narratives-and-mysteries.md` 卷首
- **光影时段**：温暖暮色阳光斜照粗砺混凝土墙（Warm Sunset Light across Gritty Concrete Graffiti Wall）
- **图注模板**：`*图 9-1：街头塔罗壁画与幽蓝凝视——暮色余晖斜照粗砺水泥外墙，浓烈红、黄、青、蓝表现主义故障涂鸦绘制出“高塔 / 星星 / 恶魔 / 太阳”意象；而远处高架天桥的阴影深处，一道西装剪影的双目泛着异常电蓝色微光，悄然俯瞰着整座城市。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 in-game tarot mural aesthetic inspired by bold expressionist street-art brushwork, cinematic 16:9 widescreen, sharp sunlit-to-dusk photographic environmental realism. Warm golden-amber late-afternoon sun raking obliquely across a massive gritty weathered concrete urban overpass wall covered in vivid thick-paint expressionist street graffiti murals—raw slashing brushstrokes in cyber yellow (#FCEE0A), crimson red (#FF003C), electric cyan (#00F0FF), and cobalt blue with subtle chromatic-aberration glitch offsets depicting four abstract symbolic silhouettes side-by-side: a lightning-cracked monolith tower, an eight-pointed star bursting in paint drips, a stylized geometric horned mask, and a radiant spiked sun disc. In the lower sunlit foreground sit rusty trash bins, tall swaying palm shadows, and cracked pavement; while far across the gap on an elevated shadowed steel walkway stands a distant poised lone suited silhouette whose tiny eyes emit an eerie piercing electric-blue (#00F0FF) pinpoint glow. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

### 10 · 第十卷：`10-vol10-ripperdoc-transmedia-studio.png`
- **嵌入位置**：`chapters/10-transmedia-canon-and-glossary.md` 卷首
- **光影时段**：明亮百叶窗斜阳工业室内光（Clean Sunlit Industrial Studio & Ripperdoc Clinic）
- **图注模板**：`*图 10-1：跨媒介赛博档案馆——明亮洁净的白黄黑工业风工作室兼义体空间，午后百叶窗斜阳洒在金属义体椅、墙面医疗显示屏与中央夜之城微缩全息沙盘上，前景工作台铺展着复古桌面角色扮演地图与多面骰子，串联起从 1988 年桌游到 2077 电子宇宙的近四十年正史。*`
- **英文提示词**：
```text
Authentic Cyberpunk 2077 clean industrial interior design (inspired by Viktor Vektor's crisp clinic meets modern tabletop studio), cinematic 16:9 widescreen, sharp warm-daylight painterly realism. Bright afternoon sunlight streaming through horizontal slatted metal blinds across clean painted white-grey concrete walls accented with bold industrial cyber-yellow (#FCEE0A) painted framing beams and matte-black tool cabinets. Background holds a crisp modern white-and-black articulated medical ripperdoc chair, clean stainless-steel surgical tray, and blank glowing cyan diagnostic wall monitors (no text); center-right rises a glowing amber-and-cyan 3D holographic miniature terrain map of a coastal skyscraper peninsula above a sleek drafting table; foreground warm wooden desk displays rolled hand-drawn vintage retro grid city blueprint maps, translucent glowing neon polyhedral dice, brass drafting tools, and blank geometric-covered artbook hardcovers. Optimistic crisp heritage-meets-future tribute to the entire Cyberpunk universe. No legible text, no letters, no numbers, no typography, no logos, no watermarks, no HUD/UI overlays. Keep distant neon signs purely abstract geometric glowing light blocks. No real-world celebrity faces or likenesses; depict figures as stylized game-accurate archetypes, profiles, or silhouettes. No Blade Runner endless rainy darkness, no crowded skies full of flying cars, no fantasy demons, no medieval armor, no plague masks.
```

---

## 四、全 58 幅正文插画与同步说明

1. 全部 **58 幅正文专题与小节插画** 的精确标题映射、文件名、图注、光影标签、英文提示词及实时状态（`done` / `pending`）均维护于 [subsection_manifest.json](./subsection_manifest.json)。
2. 既有 9 幅正宗内页图已精准归位至 `1.5`、`2.5`、`3.3`、`4.2`、`5.3`、`6.4`、`7.3`、`8.1`、`9.2`；每轮配额重置后并发补画最多 10 幅 `pending` 小节（分 2 波 × 5 张并发，遇 HTTP 429 立即止损并按冷却时间预约下一轮）。
3. 每轮落盘审看后运行：
   ```bash
   python3 scripts/sync_illustrations.py
   ```
   该脚本幂等同步 manifest 状态、各卷对应 `##` 小节下的插画与图注、`GALLERY.md` 实时进度与待画表、`README.md` 概览，并调用 `scripts/build_compendium.py` 完成全量 `PIL` / Mermaid / 禁错词 / 断链校验与单卷合集重编译。
