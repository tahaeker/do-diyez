"""VocalScope Aşama 3 için düzenlenebilir UML şekillerini üretir."""

from pathlib import Path
from xml.sax.saxutils import escape


TARGET = Path(__file__).resolve().parents[1] / "docs" / "tasarim" / "uml"
INK = "#192c42"
LINE = "#344e6e"
MUTED = "#4a5f76"
PAPER = "#fcfdff"
WHITE = "#ffffff"
BLUE = "#eaf3fd"
TEAL = "#e8f6f2"
AMBER = "#fff3dc"
RED = "#fff0ee"


class Diagram:
    def __init__(self, number, kind, title, desc, height, width=880):
        code = number if number.startswith("E") else f"UML-{number}"
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="baslik aciklama" xml:lang="tr">',
            f'<title id="baslik">{code} · {escape(kind)} · {escape(title)}</title>',
            f'<desc id="aciklama">{escape(desc)}</desc>',
            f'''<defs>
  <marker id="ok" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto">
    <path d="M 1 1 L 11 6 L 1 11" fill="none" stroke="{LINE}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
  </marker>
  <marker id="dolu" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto">
    <path d="M 1 1 L 13 7 L 1 13 Z" fill="{LINE}"/>
  </marker>
  <marker id="genel" viewBox="0 0 16 16" refX="15" refY="8" markerWidth="16" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto">
    <path d="M 1 1 L 15 8 L 1 15 Z" fill="{WHITE}" stroke="{LINE}" stroke-width="1.6" stroke-linejoin="round"/>
  </marker>
</defs>
<g font-family="Arial, Helvetica, sans-serif" fill="{INK}" stroke-linejoin="round">''',
        ]
        self.number = number
        self.rect(0, 0, width, height, PAPER, stroke="none")
        upper_kind = kind.replace("i", "İ").upper()
        self.text(25, 29, f"{code} · {upper_kind}", size=15, weight=700, color=MUTED)
        self.text(25, 60, title, size=29, weight=700)
        self.line([(25, 77), (width - 25, 77)], color="#cfdae7", width=1)

    def text(self, x, y, value, size=19, *, anchor="start", weight=400, color=INK, underline=False, halo=False):
        decoration = ' text-decoration="underline"' if underline else ""
        outline = f' stroke="{PAPER}" stroke-width="5" paint-order="stroke fill"' if halo else ""
        self.items.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color}"{decoration}{outline}>{escape(value)}</text>'
        )

    def lines(self, x, y, values, *, size=19, step=25, anchor="start", weight=400, color=INK):
        for i, value in enumerate(values):
            self.text(x, y + i * step, value, size, anchor=anchor, weight=weight, color=color)

    def rect(self, x, y, w, h, fill=WHITE, *, radius=0, stroke=LINE, width=1.7, dashed=False):
        pattern = ' stroke-dasharray="8 6"' if dashed else ""
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{pattern}/>'
        )

    def line(self, points, *, arrow="", dashed=False, color=LINE, width=1.7):
        coords = " ".join(f"{x},{y}" for x, y in points)
        pattern = ' stroke-dasharray="7 5"' if dashed else ""
        marker = f' marker-end="url(#{arrow})"' if arrow else ""
        self.items.append(
            f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linecap="round"{pattern}{marker}/>'
        )

    def ellipse(self, x, y, rx, ry, fill=WHITE):
        self.items.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{LINE}" stroke-width="1.7"/>')

    def polygon(self, points, fill=WHITE, *, stroke=LINE):
        coords = " ".join(f"{x},{y}" for x, y in points)
        self.items.append(f'<polygon points="{coords}" fill="{fill}" stroke="{stroke}" stroke-width="1.7"/>')

    def node(self, x, y, w, h, *values, fill=BLUE, radius=10):
        self.rect(x, y, w, h, fill, radius=radius)
        self.lines(x + w / 2, y + h / 2 + 6 - 12 * (len(values) - 1), values, anchor="middle", weight=700, step=24)

    def initial(self, x, y):
        self.ellipse(x, y, 8, 8, INK)

    def final(self, x, y):
        self.ellipse(x, y, 12, 12)
        self.ellipse(x, y, 7, 7, INK)

    def flow_final(self, x, y):
        self.ellipse(x, y, 11, 11)
        self.line([(x-4,y-4),(x+4,y+4)])
        self.line([(x+4,y-4),(x-4,y+4)])

    def decision(self, x, y):
        self.polygon([(x, y-13), (x+19, y), (x, y+13), (x-19, y)], AMBER)

    def bar(self, x1, x2, y):
        self.rect(x1, y-3, x2-x1, 6, INK, stroke="none")

    def note(self, x, y, w, h, *values, fill=AMBER, size=18):
        self.polygon([(x,y), (x+w-15,y), (x+w,y+15), (x+w,y+h), (x,y+h)], fill)
        self.line([(x+w-15,y), (x+w-15,y+15), (x+w,y+15)])
        self.lines(x+12, y+25, values, size=size, step=23)

    def classifier(self, x, y, w, name, values=(), *, fill=BLUE, stereotype=None, instance=False):
        header = 58 if stereotype else 37
        height = header + (12 + 24 * len(values) if values else 0)
        self.rect(x, y, w, height, fill)
        if stereotype:
            self.text(x+w/2, y+22, stereotype, size=17, anchor="middle", color=MUTED)
        self.text(x+w/2, y+header-11, name, anchor="middle", weight=700, underline=instance)
        if values:
            self.line([(x,y+header), (x+w,y+header)])
            self.lines(x+11, y+header+25, values, size=17, step=24)
        return height

    def package(self, x, y, w, h, name, *, label=None, fill=BLUE, tab=103):
        self.polygon([(x,y+22),(x,y),(x+tab,y),(x+tab,y+22),(x+w,y+22),(x+w,y+h),(x,y+h)], fill)
        self.line([(x,y+22),(x+tab,y+22)])
        if label:
            self.text(x+12, y+49, label, size=16, color=MUTED)
            self.text(x+12, y+74, name, weight=700)
        else:
            self.text(x+12, y+52, name, weight=700)

    def frame(self, x, y, w, h, label, tab=135):
        self.rect(x, y, w, h, "none")
        self.polygon([(x,y),(x+tab,y),(x+tab,y+17),(x+tab-13,y+29),(x,y+29)], BLUE)
        self.text(x+9, y+21, label, size=16, weight=700)

    def write(self):
        self.items += ["</g>", "</svg>", ""]
        (TARGET / f"{self.number}.svg").write_text("\n".join(self.items), encoding="utf-8", newline="\n")


def actor(d, x, y, *values):
    d.ellipse(x, y, 10, 10)
    d.line([(x,y+10),(x,y+42)])
    d.line([(x-20,y+23),(x+20,y+23)])
    d.line([(x-17,y+64),(x,y+42),(x+17,y+64)])
    d.lines(x, y+88, values, anchor="middle", weight=700, size=17, step=21)


def use_case():
    d = Diagram("01", "Kullanım durumu", "Deneme sahibinin gerçekleştirdiği işler",
                "Kayıt sahibi, masaüstünde kayıt ve canlı iz kullanır. Masaüstünde ve telefonda geçmişi, "
                "sonuçları ve kayıt kesitlerini açar. Geçerli eşlemede ayrı şarkı kesitini, geçerli ölçümde "
                "olgusal açıklamayı açabilir. İsteğe bağlı dış hizmet yalnız açıklamaya katılır.", 566)
    d.rect(155, 95, 563, 402, WHITE)
    d.text(173, 124, "VocalScope", weight=700)
    # Aktör ilişkileri sürekli, kullanım durumları arasındaki uzatmalar kesiklidir.
    for points in [
        [(102,254),(188,176)], [(102,268),(188,258)], [(102,281),(188,343)],
        [(100,295),(147,413),(448,413),(473,362)], [(65,298),(65,457),(194,457)],
        [(776,364),(691,343)],
    ]:
        d.line(points)
    d.line([(470,264),(415,264)], arrow="ok", dashed=True)
    d.line([(552,317),(537,303),(415,282)], arrow="ok", dashed=True)
    actor(d, 80, 231, "Kayıt", "sahibi")
    actor(d, 797, 339, "Dış açıklama", "hizmeti")
    cases = [
        (308,176,120,27,"Kayıt ve canlı iz",BLUE), (303,258,115,30,"Kendi sesini dinle",TEAL),
        (303,343,115,29,"Geçmişi aç",BLUE), (310,457,116,27,"Denemeleri karşılaştır",BLUE),
        (579,264,109,29,"Şarkı kesitini dinle",TEAL),
        (579,343,112,29,"Açıklamayı gör",AMBER),
    ]
    for x,y,rx,ry,label,fill in cases:
        d.ellipse(x,y,rx,ry,fill)
        d.text(x,y+6,label,anchor="middle",weight=700,size=17)
    d.text(440,239,"«extend»",size=14,anchor="middle")
    d.text(485,310,"«extend»",size=14,anchor="middle")
    d.note(449,137,249,78,"Kayıt ve canlı iz: masaüstü.","Dinleme ve geçmiş: masaüstü","ve telefon.",size=16)
    d.text(171,525,"Şarkı kesiti için geçerli eşleme, açıklama için geçerli ölçüm gerekir.",size=18)
    d.write()


def activity():
    d = Diagram("02", "Etkinlik", "Kayıttan seçili kesiti dinlemeye",
                "Mikrofon izni ve aygıt varsa kayıt başlar. Yerel ses biriktirme ve canlı iz paraleldir. "
                "Grafik hazır ve eşlenmiş hedefi gösterebilir, şarkı kayıt sırasında çalmaz. Kalıcı saklama "
                "sonrası açık istekle analiz arkada yürür ve geçerli deneme aralığı ölçüm olmasa da erişim denetimiyle oynatılır.", 695)
    d.rect(24,96,520,533,"none")
    d.rect(544,96,312,533,"none")
    d.rect(24,96,520,34,BLUE)
    d.rect(544,96,312,34,TEAL)
    d.text(284,119,"Tarayıcı",anchor="middle",weight=700)
    d.text(700,119,"Uygulama ve işleyici",anchor="middle",weight=700)
    d.initial(286,149)
    d.line([(286,157),(286,170)],arrow="ok")
    d.node(184,170,204,33,"Mikrofonu denetle")
    d.line([(286,203),(286,217)],arrow="ok")
    d.decision(286,230)
    d.line([(267,230),(103,230),(103,258)],arrow="ok")
    d.text(172,220,"[erişilemiyor]",size=16,anchor="middle")
    d.node(28,258,150,41,"Durumu göster",fill=AMBER)
    d.line([(103,299),(103,330)],arrow="ok")
    d.final(103,343)
    d.line([(286,243),(286,277)],arrow="ok")
    d.text(304,266,"[erişim var]",size=16)
    d.bar(192,497,280)
    d.line([(214,283),(214,308)],arrow="ok")
    d.line([(387,283),(387,308)],arrow="ok")
    d.node(140,308,148,64,"Sesi","biriktir")
    d.node(316,308,184,64,"Canlı izi","göster")
    d.line([(214,372),(214,445)],arrow="ok")
    d.line([(387,372),(387,445)],arrow="ok")
    d.note(565,174,272,70,"Hazır hedef grafikte görünür.","Kayıtta şarkı çalmaz.",size=16)
    d.line([(565,225),(524,225),(524,341),(500,341)],dashed=True)
    d.bar(192,440,448)
    d.line([(286,451),(286,461),(573,461)],arrow="ok")
    d.text(304,479,"Bitir ve kaydet",size=16)
    d.node(573,437,250,48,"Denemeyi kalıcı sakla",fill=TEAL)
    d.line([(698,485),(698,505)],arrow="ok")
    d.bar(605,798,508)
    d.line([(768,511),(768,536)],arrow="ok")
    d.polygon([(654,536),(825,536),(825,569),(654,569),(666,552)],TEAL)
    d.text(745,558,"Analiz isteği",anchor="middle",size=17,weight=700)
    d.line([(768,569),(768,582)],arrow="ok")
    d.node(687,582,148,38,"Analizi yürüt",fill=TEAL)
    d.line([(768,620),(768,644)],arrow="ok")
    d.flow_final(768,655)
    d.line([(615,511),(615,546),(498,546)],arrow="ok")
    d.node(276,525,222,42,"Aralığı seç ve dinle")
    d.line([(387,567),(387,605)],arrow="ok")
    d.flow_final(387,616)
    d.text(29,678,"Dinleme için geçerli aralık ve sahiplik yeterlidir. Analiz açık istekle başlar.",size=17)
    d.write()


def state_machine():
    d = Diagram("03", "Durum makinesi", "Analizin durumu ve silmenin etkisi",
                "Analiz isteği beklemede başlar. İşleyici alınca işlenir. Geçerli kaynakla hazır, ölçüm "
                "yetersiz veya başarısız olur. Deneme ve özel referansın erişim durumu bağımsızdır. "
                "Kaynak silinmişse veya iş kirası geçersizse geç sonuç yayımlanmaz. "
                "Özel referans silinse de denemenin kendi sesi erişilebilir kalır.", 577)
    d.frame(24,96,831,294,"stm Analiz sürümü",172)
    d.initial(55,235)
    d.line([(63,235),(108,235)],arrow="ok")
    d.node(108,207,134,56,"Beklemede")
    d.line([(242,235),(372,235)],arrow="ok")
    d.text(307,222,"işi al",anchor="middle",size=17)
    d.node(372,207,138,56,"İşleniyor")
    for y, label, transition, fill in [
        (158,"Hazır","ölçüm geçerli",TEAL),
        (235,"Ölçüm yetersiz","dayanak yetersiz",AMBER),
        (312,"Başarısız","işleme hatası",RED),
    ]:
        d.line([(510,235),(537,235),(537,y),(657,y)],arrow="ok")
        d.text(595,y-9,transition,anchor="middle",size=15)
        d.node(657,y-23,170,46,label,fill=fill)
    d.note(100,321,514,59,"Yayın işleminde kaynak erişimini ve iş kirasını doğrula.",
           "[kaynak silinmiş veya iş kirası geçersiz] Sonucu yayımlama.",size=16)
    d.line([(431,321),(431,265)],dashed=True)
    d.frame(24,409,831,123,"stm Kaynak erişimi",173)
    d.initial(67,491)
    d.line([(75,491),(114,491)],arrow="ok")
    d.node(114,470,147,42,"Erişilebilir",fill=TEAL)
    d.line([(261,491),(467,491)],arrow="ok")
    d.text(363,480,"silmeyi onayla",size=17,anchor="middle")
    d.node(467,470,171,42,"Erişim kapalı",fill=RED)
    d.lines(658,480,("Deneme ya da","özel referans"),size=17,step=21)
    d.text(25,557,"Özel referans silinse de denemenin kendi sesi erişilebilir kalır.",size=17)
    d.write()


def classes():
    d = Diagram("04", "Sınıf", "Bir bulgu kendi sesine nasıl bağlanır?",
                "Kayıt sahibinin çok sayıda denemesi olabilir. Bir denemenin bir sesi ve sıfır veya daha çok "
                "analiz sürümü vardır. Ölçüm ve bulgu aynı analiz sürümüne ve deneme aralığına bağlıdır. "
                "Referanslı bulguda aynı bağa referans aralığı ve yarım ses cinsinden ton eklenir.", 625)
    d.classifier(33,100,193,"Kayıt Sahibi",("sahip kimliği",))
    d.classifier(346,100,185,"Deneme",("deneme kimliği",))
    d.classifier(663,100,184,"Özel Ses",("süre (ms)",))
    d.classifier(346,250,185,"Analiz Sürümü",("sürüm no.", "yöntem, hedef, ton"))
    d.classifier(33,250,193,"Bulgu",("açıklama","kanıt durumu"),fill=TEAL)
    d.classifier(663,250,184,"Ölçüm",("değer ve birim","geçerlilik"),fill=TEAL)
    d.classifier(33,425,193,"Eşleme",("referans aralığı (ms)", "ton ve yerel geçiş farkı"),fill=AMBER)
    d.classifier(346,425,185,"Ses Aralığı",("başlangıç (ms)", "bitiş (ms)"))
    d.classifier(663,425,184,"Referans Sürümü",("sürüm no.",))
    for points, labels in [
        ([(226,137),(346,137)],[(239,125,"1"),(300,125,"0..*")]),
        ([(531,137),(663,137)],[(543,125,"1"),(634,125,"1")]),
        ([(436,173),(436,250)],[(446,195,"1"),(447,240,"0..*")]),
        ([(226,289),(346,289)],[(238,279,"0..*"),(319,279,"1")]),
        ([(531,289),(663,289)],[(543,279,"1"),(618,279,"0..*")]),
        ([(133,347),(133,425)],[(145,369,"1"),(145,415,"0..1")]),
        ([(226,459),(346,459)],[(239,448,"0..*"),(319,448,"1")]),
        ([(226,495),(289,495),(289,549),(616,549),(616,494),(663,494)],
         [(238,485,"0..*"),(637,484,"1")]),
        ([(755,347),(755,379),(465,379),(465,425)],[(766,369,"0..*"),(475,415,"1")]),
    ]:
        d.line(points)
        for x,y,label in labels:
            d.text(x,y,label,size=16)
    d.line([(87,347),(87,396),(318,396),(318,478),(346,478)])
    d.text(98,380,"0..*",size=16)
    d.text(328,470,"1",size=16)
    d.line([(197,347),(197,366),(560,366),(560,330),(663,330)])
    d.text(204,360,"0..*",size=16)
    d.text(641,321,"1",size=16)
    d.text(360,573,"ton (yarım ses) · yerel geçiş farkı (ms)",size=17,color=MUTED)
    d.note(30,581,817,32,"{ Aynı deneme ve analiz sürümünün ölçümü kullanılır. Aralık [başlangıç, bitiş) biçimindedir. }",size=16)
    d.write()


def objects():
    d = Diagram("05", "Nesne", "Üç deneme ve bir denemenin iki analizi",
                "Örnek K1 sahibinin D1, D2 ve D3 adlı üç ayrı denemesi vardır. D1’de A1 ve A2 sürümleri "
                "aynı sesi kullanır. B1’in M1 ölçümü A2’ye aittir. İki kaynak aralığı ve +220 ms "
                "yerel geçiş farkı örnek veridir. Eğilim için aynı hedef ve karşılaştırılabilir bölümde "
                "en az üç ayrı deneme gerekir.", 583)
    d.classifier(330,95,220,"K1 : Kayıt Sahibi",instance=True)
    for x, name, v in [(58,"D1","özgün ses = S1"),(330,"D2","özgün ses = S2"),(602,"D3","özgün ses = S3")]:
        d.classifier(x,180,220,f"{name} : Deneme",(v,),instance=True)
        cx=x+110
        sx=440+(cx-440)//8
        d.line([(sx,132),(sx,154),(cx,154),(cx,180)])
    d.classifier(58,307,219,"A1 : Analiz Sürümü",("sürüm = 1",),instance=True)
    d.classifier(330,307,220,"A2 : Analiz Sürümü",("sürüm = 2",),instance=True)
    d.classifier(602,307,220,"M1 : Ölçüm",("geçiş farkı = +220 ms",),instance=True, fill=TEAL)
    d.classifier(330,430,220,"B1 : Bulgu",("kayıt = D1, referans = R1",),instance=True, fill=TEAL)
    d.line([(168,253),(168,307)])
    d.line([(220,253),(220,275),(440,275),(440,307)])
    d.line([(550,342),(602,342)])
    d.line([(440,380),(440,430)])
    d.line([(712,380),(712,466),(550,466)])
    d.note(46,433,249,76,"Deneme [24000, 24800) ms","Referans [40000, 40800) ms","Örnek aralıklar",size=16)
    d.line([(295,465),(330,465)],dashed=True)
    d.text(27,537,"Eğilim sayımında D1 iki analiz sürümüyle bir deneme olarak sayılır.",size=18)
    d.text(27,561,"Dinlenebilir özet en az üç ayrı, karşılaştırılabilir denemenin kesitine bağlanır.",size=18)
    d.write()


def packages():
    d = Diagram("06", "Paket", "Tasarım sorumluluklarının bağımlılıkları",
                "Arayüz kayıt, geçmiş ve incelemeye bağımlıdır. Geçmiş inceleme modelini kullanır. "
                "İnceleme analiz ile açıklamaya, analiz kayıt modeline, açıklama ve çevre uygulayıcıları "
                "analiz veya kayıt tarafındaki sözleşmelere bağımlıdır.", 452)
    for x,y,w,h,name in [
        (30,109,217,79,"Kullanıcı arayüzü"), (329,109,205,79,"Kişisel geçmiş"), (619,109,229,79,"İnceleme ve kesit"),
        (30,251,217,79,"Kayıt ve referans"), (329,251,205,79,"Analiz ve ölçüm"), (619,251,229,79,"Olgusal açıklama"),
        (329,357,227,74,"Depolama uyarlaması"),
    ]:
        d.package(x,y,w,h,name,fill=TEAL if x==619 else BLUE)
    for pts in [
        [(247,151),(329,151)], [(534,151),(619,151)], [(138,188),(138,251)],
        [(119,109),(119,92),(703,92),(703,109)], [(734,188),(734,273)],
        [(619,176),(435,225),(435,251)], [(329,291),(247,291)], [(619,291),(534,291)],
        [(329,397),(136,397),(136,330)],
    ]:
        d.line(pts,arrow="ok",dashed=True)
    d.text(570,400,"Kesik ok bağımlılığa gider.",size=17,color=MUTED)
    d.write()


def component(d, x, y, w, h, *values, fill=BLUE):
    d.rect(x,y,w,h,fill)
    d.rect(x+w-28,y+10,17,18,WHITE,width=1.3)
    d.rect(x+w-31,y+13,8,4,WHITE,width=1.1)
    d.rect(x+w-31,y+20,8,4,WHITE,width=1.1)
    d.lines(x+w/2,y+h/2+15-11*(len(values)-1),values,anchor="middle",weight=700,step=23)


def assembly(d, left, right, x, y, *, reverse=False):
    if reverse:
        d.line([(left,y),(x-7,y)])
        d.line([(x+12,y),(right,y)])
        arc = f"M {x} {y-12} A 12 12 0 0 1 {x} {y+12}"
    else:
        d.line([(left,y),(x-12,y)])
        d.line([(x+7,y),(right,y)])
        arc = f"M {x} {y-12} A 12 12 0 0 0 {x} {y+12}"
    d.items.append(f'<path d="{arc}" fill="none" stroke="{LINE}" stroke-width="1.8"/>')
    d.ellipse(x,y,7,7)


def components():
    d = Diagram("07", "Bileşen", "Uygulama hangi arayüzlerden hizmet alır?",
                "Tarayıcı kayıt ve inceleme arayüzünü uygulamadan alır. İşleyici ve uygulama kalıcı iş "
                "arayüzünü kullanır. Uygulamadaki açıklama birimi yerel açıklama sağlayabilir ve isteğe "
                "bağlı dış açıklama arayüzünü izinli ölçülerle çağırabilir.", 544)
    component(d,30,126,200,65,"Tarayıcı")
    component(d,650,126,198,65,"Modüler uygulama",fill=TEAL)
    assembly(d,230,650,440,158)
    d.text(440,132,"Kayıt ve inceleme",anchor="middle",size=18)
    component(d,30,267,200,63,"Analiz işleyicisi")
    component(d,650,267,198,63,"Kalıcı iş yönetimi",fill=TEAL)
    assembly(d,230,650,440,299)
    d.text(440,272,"Kalıcı iş alma",anchor="middle",size=18)
    d.line([(751,191),(751,215)])
    d.line([(751,240),(751,267)])
    d.items.append(f'<path d="M 739 227 A 12 12 0 0 1 763 227" fill="none" stroke="{LINE}" stroke-width="1.8"/>')
    d.ellipse(751,233,7,7)
    d.text(726,238,"Kalıcı iş açma",anchor="end",size=18)
    component(d,30,415,233,67,"Dış açıklama hizmeti",fill=AMBER)
    component(d,650,411,198,75,"Açıklama birimi",fill=TEAL)
    assembly(d,263,650,442,449,reverse=True)
    d.text(443,424,"İsteğe bağlı açıklama",anchor="middle",size=18)
    d.line([(848,158),(862,158),(862,448),(848,448)])
    d.text(648,378,"Yerel birim ölçümden açıklama üretir.",anchor="end",size=17,color=MUTED)
    d.text(30,518,"Daire sağlanan, açık yay gereken arayüzü gösterir. Dış arayüz yalnız izinli ölçüleri alır.",size=17)
    d.write()


def composite_structure():
    d = Diagram("08", "Birleşik yapı", "Analiz işleyicisinin içindeki parçalar",
                "İş portu işi eşgüdüm parçasına verir. Eşgüdüm sahibi ve kaynak sürümünü doğrular, sesi "
                "ölçer ve varsa referansı eşler. Ölçülemeyen aralığın neden etiketi kanıt yayınına gelir. "
                "Yayın parçası kaynak ve iş kirasını tekrar denetleyerek sonucu kendi işleminde yayımlar.", 557)
    d.rect(37,113,806,376,"none")
    d.text(57,145,"Analiz İşleyicisi",weight=700,size=22)
    parts = [
        (78,219,197,70,"yürütücü : Eşgüdüm",BLUE),
        (342,171,201,60,"ölçer : Ses Ölçümü",TEAL),
        (342,285,201,60,"eşleyici : Eşleme",TEAL),
        (616,219,194,70,"yazıcı : Kanıt Yayını",AMBER),
    ]
    for x,y,w,h,label,color in parts:
        d.rect(x,y,w,h,color)
        d.text(x+w/2,y+h/2+6,label,anchor="middle",weight=700,size=17)
    for pts in [
        [(43,252),(78,252)], [(275,240),(303,240),(303,201),(342,201)],
        [(275,268),(303,268),(303,315),(342,315)],
        [(543,201),(576,201),(576,239),(616,239)],
        [(543,315),(576,315),(576,269),(616,269)],
        [(751,289),(751,355),(843,355)],
        [(440,113),(440,171)], [(409,231),(409,285)],
        [(176,289),(176,389),(696,389),(696,289)],
    ]:
        d.line(pts)
    for x,y in [(37,252),(78,252),(275,240),(342,201),(275,268),(342,315),(543,201),(616,239),
                (543,315),(616,269),(751,289),(843,355),(440,113),(440,171),(409,231),(409,285),
                (176,289),(696,289)]:
        d.rect(x-6,y-6,12,12,WHITE)
    d.text(51,236,"iş",size=16)
    d.text(461,105,"yetkili ses",size=17)
    d.text(829,342,"sonuç",anchor="end",size=17)
    d.line([(576,316),(576,358),(541,358)],dashed=True,color=MUTED,width=1)
    d.text(344,370,"ölçüm ya da boşluğun neden etiketi",size=16)
    d.text(443,416,"iş kirası ve kaynak durumu",anchor="middle",size=17)
    d.note(105,432,675,42,"Yayın, erişilebilir kanıtı veya ölçüm boşluğunun nedenini bildirir.",size=17)
    d.text(30,526,"Küçük kareler porttur. Sürekli çizgiler iç bağlantıyı veya sınır portunun devrini gösterir.",size=16)
    d.write()


def deployment_node(d, x, y, w, h, label, *values, fill=BLUE):
    rise=14
    d.polygon([(x,y),(x+rise,y-rise),(x+w+rise,y-rise),(x+w,y)],fill)
    d.polygon([(x+w,y),(x+w+rise,y-rise),(x+w+rise,y+h-rise),(x+w,y+h)],fill)
    d.rect(x,y,w,h,fill)
    d.text(x+w/2,y+24,label,anchor="middle",size=17,color=MUTED)
    d.lines(x+w/2,y+51,values,anchor="middle",weight=700,size=18,step=23)


def deployment():
    d = Diagram("09", "Dağıtım", "Özel ses hangi ortamda kalır?",
                "Mikrofon, canlı grafik ve oynatma tarayıcıdadır. Tarayıcı yayın alan adından HTTPS ile "
                "uygulamaya bağlanır. Sunucu ve işleyici PostgreSQL’de kalıcı iş ve kayıt durumuna, "
                "özel nesne deposunda ses baytlarına erişir. Dış hizmet yalnız izinli ölçü ve hedef kodu alır.", 541)
    d.rect(292,95,556,314,"none",dashed=True)
    d.text(314,122,"VocalScope özel çalışma ortamı",weight=700)
    deployment_node(d,28,168,190,103,"«çalışma ortamı»","Tarayıcı","Mikrofon ve canlı iz")
    deployment_node(d,322,168,195,88,"«çalışma ortamı»","Modüler uygulama",fill=TEAL)
    deployment_node(d,622,168,198,88,"«çalışma ortamı»","Asenkron işleyici",fill=TEAL)
    deployment_node(d,322,321,195,70,"«veri deposu»","PostgreSQL")
    deployment_node(d,622,321,198,70,"«veri deposu»","Özel ses deposu")
    deployment_node(d,490,464,230,65,"«dış düğüm»","Açıklama hizmeti",fill=AMBER)
    d.line([(218,219),(322,219)])
    d.text(269,206,"HTTPS",anchor="middle",size=15,halo=True)
    d.lines(35,304,("Yayın alan adı → uygulama","Alan adı yayın aşamasında","bağlanır."),size=16,step=22)
    d.line([(412,256),(412,321)])
    d.text(401,281,"iş ve kayıt",anchor="end",size=15,halo=True)
    d.line([(671,256),(671,273),(495,273),(471,298),(471,321)])
    d.text(574,264,"iş al / sonucu yaz",anchor="middle",size=15,halo=True)
    d.line([(482,256),(482,290),(648,290),(648,321)])
    d.text(548,313,"özel ses",anchor="middle",size=15,halo=True)
    d.line([(724,256),(724,321)])
    d.text(733,281,"özel ses",size=15,halo=True)
    d.line([(322,238),(305,238),(305,441),(603,441),(603,464)])
    d.text(449,432,"HTTPS · ölçü, birim, hedef kodu",anchor="middle",size=16,halo=True)
    d.write()


def profile():
    d = Diagram("10", "Profil", "Özel ses ve kanıt kuralları modelde nasıl görünür?",
                "VocalScope Veri Profili iki stereotiple UML Class üstmodel sınıfını genişletir. Üçgen her "
                "stereotipten üstmodel sınıfına bakar. Veri Modeli profili uygular ve sınıflarda stereotip "
                "etiketleriyle değerleri gösterir.", 556)
    d.package(24,97,501,438,"VocalScope Veri Profili",label="«profile»",fill="#f4f8fd",tab=111)
    d.package(651,97,207,438,"Veri Modeli",fill="#f4faf8",tab=101)
    d.classifier(47,197,220,"ÖzelSes",("erişimKapsamı : Metin",),stereotype="«stereotype»")
    d.classifier(47,344,220,"KanıtlıBulgu",("kaynakZorunlu : Mantıksal",),stereotype="«stereotype»")
    d.classifier(369,274,133,"UML::Class",stereotype="«metaclass»",fill=WHITE)
    d.line([(267,226),(314,226),(314,292),(369,292)],arrow="dolu",width=2)
    d.line([(267,373),(314,373),(314,314),(369,314)],arrow="dolu",width=2)
    d.line([(651,171),(525,171)],arrow="ok",dashed=True)
    d.text(588,160,"«apply»",anchor="middle",size=17)
    d.classifier(658,197,195,"Özel Ses",("erişimKapsamı = sahip",),stereotype="«ÖzelSes»",fill=TEAL)
    d.classifier(658,344,195,"Bulgu",("kaynakZorunlu = doğru",),stereotype="«KanıtlıBulgu»",fill=TEAL)
    d.line([(157,439),(157,458)],dashed=True)
    d.note(47,458,455,53,"{ Yayın için ölçüm, sürüm, aralık ve sahip gerekir. }",size=17)
    d.write()


def lifelines(d, participants, bottom):
    for x, w, label in participants:
        d.rect(x-w/2,132,w,39,BLUE)
        d.text(x,158,label,anchor="middle",weight=700,size=18)
        d.line([(x,171),(x,bottom)],dashed=True,color="#7b8ca1",width=1.3)


def message(d, start, end, y, label, *, reply=False, size=16):
    d.line([(start,y),(end,y)],arrow="ok" if reply else "dolu",dashed=reply)
    d.text((start+end)/2,y-9,label,anchor="middle",size=size,halo=True)


def save_sequence():
    d = Diagram("11", "Sıra", "Kaydetme yanıtı kaybolduğunda tekrar",
                "İlk kayıtta ses kalıcı saklanır, sonra deneme ve işlem sonucu birlikte yazılır. İlk yanıt "
                "kaybolsa da aynı sahip ve anahtarla aynı içerik özeti D1’i geri döndürür. Farklı içerik "
                "özeti 409 alır. Eşzamanlı tekrarlar aynı işlem kaydına bağlanır.", 641)
    d.frame(24,95,832,521,"sd Denemeyi sakla",166)
    browser, app, db, store = 112, 354, 584, 774
    lifelines(d,[(browser,145,"Tarayıcı"),(app,151,"Uygulama"),(db,151,"PostgreSQL"),(store,158,"Özel ses deposu")],596)
    d.rect(app-5,194,10,147,TEAL,width=1.3)
    message(d,browser,app-5,194,"Kaydet(K, Özet1)")
    message(d,app+5,store,225,"Özgün sesi kalıcılaştır")
    message(d,store,app+5,255,"Ses saklandı",reply=True)
    message(d,app+5,db,286,"D1 ve işlem sonucunu yaz")
    message(d,db,app+5,316,"İşlem tamamlandı",reply=True)
    d.line([(app-5,341),(217,341)],dashed=True)
    d.ellipse(217,341,5,5,INK)
    d.text(284,332,"D1 yanıtı kaybolur",size=16,anchor="middle",halo=True)
    d.rect(app-5,388,10,184,TEAL,width=1.3)
    message(d,browser,app-5,388,"Kaydet(K, Özet)")
    message(d,app+5,db,419,"Sahip ve anahtarla sonucu oku")
    message(d,db,app+5,450,"D1 ve Özet1",reply=True)
    d.frame(45,466,513,119,"alt",60)
    d.line([(45,532),(558,532)],dashed=True)
    d.text(123,487,"[Özet = Özet1]",size=16)
    d.text(123,551,"[Özet ≠ Özet1]",size=16)
    message(d,app-5,browser,517,"Aynı D1",reply=True)
    message(d,app-5,browser,579,"409 · İçerik çakışması",reply=True)
    d.write()


def listen_sequence():
    d = Diagram("12", "Sıra", "Bir bulgunun iki ses saatinde dinlenmesi",
                "Örnek B1 bulgusunun analizi A2’dir. Uygulama bulgunun sahipliğini ve kaynak zincirini "
                "doğrular. Deneme kesiti D1’de 24000 ile 24800 ms, referans kesiti R1’de 40000 ile "
                "40800 ms arasındadır. Örnek nota geçiş farkı +220 ms’dir. Her oynatmada erişim yeniden "
                "doğrulanır, kesitler ayrı çalınır.", 677)
    d.frame(24,95,832,558,"sd Bulguyu aç ve kesitleri dinle",247)
    browser, app, model, store = 106, 353, 585, 774
    lifelines(d,[(browser,142,"Tarayıcı"),(app,147,"Uygulama"),(model,156,"Kaynak modeli"),(store,158,"Özel ses deposu")],632)
    message(d,browser,app,198,"B1 bulgusunu aç")
    message(d,app,model,229,"Sahipliği ve A2 zincirini doğrula")
    message(d,model,app,260,"D1 ve eşlenmiş R1 aralıkları",reply=True)
    message(d,app,browser,294,"Ölçüm, açıklama, iki kontrol",reply=True)
    d.text(805,331,"Deneme · [24000, 24800) ms",anchor="end",size=17,weight=700,halo=True)
    message(d,browser,app,369,"D1 kesitini çal")
    message(d,app,store,400,"Erişimi denetle, D1 aralığını oku")
    message(d,app,browser,430,"D1 sesini oynat",reply=True)
    d.frame(40,453,802,174,"opt",63)
    d.text(118,475,"[Referans erişilebilir ve eşleme geçerli]",size=17)
    d.text(806,511,"Referans · [40000, 40800) ms",anchor="end",size=17,weight=700,halo=True)
    message(d,browser,app,548,"R1 kesitini çal")
    message(d,app,store,579,"Erişimi denetle, R1 aralığını oku")
    message(d,app,browser,609,"R1 sesini ayrı oynat",reply=True)
    d.text(806,644,"Örnek nota geçiş farkı · +220 ms",anchor="end",size=16)
    d.write()


def communication():
    d = Diagram("13", "İletişim", "Kesit isteği hangi denetimlerden geçer?",
                "Tarayıcı doğrulanan oturumla kesiti ister. Uygulama modelden sahiplik, sürüm ve aralığı "
                "doğrular. Yetkili istekte seçili kaynağın aralığını özel depodan okur. Uygulamanın "
                "döndürdüğü oynatma bilgisi aynı kaynak zincirine dayanır.", 556)
    d.frame(24,96,832,419,"sd Kesiti aç ve oynat",188)
    d.classifier(42,135,225,"istemci : Tarayıcı",instance=True)
    d.classifier(42,350,225,"kesit : Uygulama",instance=True,fill=TEAL)
    d.classifier(634,167,203,"kanıt : Kaynak Modeli",instance=True)
    d.classifier(620,425,217,"ses : Özel Ses Deposu",instance=True)
    d.line([(152,172),(152,350)])
    d.line([(267,366),(557,366),(557,186),(634,186)])
    d.line([(267,382),(553,382),(553,443),(620,443)])
    d.line([(136,195),(136,235)],arrow="ok")
    d.lines(123,203,("1 Kesiti","iste"),anchor="end",size=17,step=21)
    d.line([(168,302),(168,257)],arrow="ok")
    d.lines(182,269,("2 Erişim varsa oynatma bilgisi","ve ses, yoksa hata"),size=17,step=22)
    d.line([(286,354),(529,354)],arrow="ok")
    d.text(289,344,"1.1 Sahibi, sürümü ve aralığı doğrula",size=17)
    d.line([(574,247),(574,213)],arrow="ok")
    d.lines(590,223,("1.2 Doğrulanan kaynak","ve kanıt bilgisi"),size=17,step=22)
    d.line([(377,396),(529,396)],arrow="ok")
    d.text(288,426,"1.3 [yetkili] Ses aralığını oku",size=17)
    d.line([(609,455),(569,455)],arrow="ok")
    d.text(608,479,"1.4 Aralığın sesini ilet",size=17,anchor="end")
    d.text(28,536,"B1 üzerinden açıldığında kanıt A2’ye, ses dosyası D1’e bağlı kalır.",size=17)
    d.write()


def embedded_interaction(d, x, y, w, title, tab, first, second, action):
    d.frame(x,y,w,67,title,tab)
    d.text(x+12,y+49,first,size=16)
    d.text(x+w-12,y+49,second,size=16,anchor="end")
    d.line([(x+75,y+48),(x+75,y+62)],dashed=True,width=1)
    d.line([(x+w-100,y+48),(x+w-100,y+62)],dashed=True,width=1)
    d.line([(x+75,y+58),(x+w-100,y+58)],arrow="dolu",width=1.3)
    d.text(x+(w-25)/2,y+50,action,size=15,anchor="middle",halo=True)


def interaction_overview():
    d = Diagram("14", "Etkileşime genel bakış", "Akış ne zaman hangi etkileşime geçer?",
                "Kayıt tamamlandığında kaydetme etkileşimi çalışır. Sahip isterse yeni analiz ister ve "
                "durumu okur. Erişilebilir bulgu iki saatli dinlemeye açılabilir. Bulgu yoksa seçili "
                "geçerli aralık dinlenebilir. Son adımda iki denemenin kesitleri sırayla karşılaştırılabilir. "
                "Eğilim için en az üç ayrı denemenin karşılaştırılabilir kesiti ve aynı hedef gerekir.", 746)
    d.frame(24,96,832,632,"sd Kayıt ve inceleme akışı",217)
    d.initial(248,136)
    d.line([(248,144),(248,157)],arrow="ok")
    embedded_interaction(d,48,157,400,"sd Kaydı tamamla",169,"Sahip","Tarayıcı","Başlat ve bitir")
    d.line([(248,224),(248,242)],arrow="ok")
    d.frame(48,242,400,44,"ref",60)
    d.text(257,272,"UML-11 · Denemeyi sakla",size=18,weight=700,anchor="middle")
    d.line([(248,286),(248,315)],arrow="ok")
    d.decision(248,328)
    d.line([(248,341),(248,359)],arrow="ok")
    d.text(264,353,"[analiz istenir]",size=16)
    embedded_interaction(d,48,359,400,"sd Analiz iste ve durumu oku",244,"Tarayıcı","Uygulama","İste ve sorgula")
    d.line([(248,426),(248,445)],arrow="ok")
    d.decision(248,458)
    d.line([(248,471),(248,499)],arrow="ok")
    d.text(265,486,"[bulgu erişilebilir]",size=16)
    d.frame(48,499,400,45,"ref",60)
    d.text(270,529,"UML-12 · Bulguyu aç ve kesitleri dinle",size=18,weight=700,anchor="middle")
    d.line([(267,328),(675,328),(675,486)],arrow="ok")
    d.text(496,316,"[aralık doğrudan seçilir]",size=16)
    d.note(506,164,329,99,"Eğilim özeti seçildiğinde en az üç","ayrı denemenin aynı hedefi ve","karşılaştırılabilir kesitleri gerekir.",size=17)
    d.line([(267,458),(588,458),(588,486)],arrow="ok")
    d.text(308,445,"[bulgu yok, ölçüm yetersiz veya sonuç hazır değil]",size=15)
    embedded_interaction(d,508,486,328,"sd Seçili aralığı dinle",187,"Sahip","Tarayıcı","Aralığı çal")
    d.line([(248,544),(248,557)],arrow="ok")
    d.line([(673,553),(673,570),(267,570)],arrow="ok")
    d.decision(248,570)
    d.line([(248,583),(248,597)],arrow="ok")
    d.decision(248,610)
    d.line([(267,610),(508,610)],arrow="ok")
    d.text(376,599,"[iki deneme seçildi]",size=16,anchor="middle")
    embedded_interaction(d,508,582,328,"sd İki kesiti sırayla çal",187,"Sahip","Tarayıcı","Önce A, sonra B")
    d.line([(673,649),(673,672),(267,672)],arrow="ok")
    d.line([(248,623),(248,659)],arrow="ok")
    d.text(267,647,"[inceleme biter]",size=16)
    d.decision(248,672)
    d.line([(248,685),(248,696)],arrow="ok")
    d.final(248,708)
    d.write()


def timing():
    d = Diagram("15", "Zamanlama", "Canlı sunum ve kayıt oynatma süreleri",
                "Canlı ölçüm aynı monoton saatte ses olayının ilk örneğinden ilk görünür kareye kadar "
                "geçen süreyi izler. Çizimde 240 ms temsili tek olaydır. Kabulde her profil ve çalışma "
                "biçiminde p95 en fazla 300 ms’dir. Oynatma ayrı dosya saatinde etiket ile açılan ilk "
                "örneği karşılaştırır. Örnek hata 80 ms, geçiş farkı +220 ms’dir.", 576)
    d.frame(24,96,831,290,"sd Canlı iz · tek olay örneği",224)
    d.text(43,152,"Aynı monoton saat (ms)",size=17,weight=700)
    for x, lab in [(238,"0"),(410,"90"),(697,"240"),(812,"300")]:
        d.line([(x,163),(x,320)],dashed=True,color="#8494a8",width=1.1)
        d.text(x,336,lab,size=16,anchor="middle")
    for y, x, label, high in [
        (196,238,"Mikrofon","İlk örnek alındı"),
        (245,410,"Yerel ölçüm","Ölçüm geçerli"),
        (294,697,"Ekran","İlk kare görünür"),
    ]:
        d.text(42,y+4,label,size=18,weight=700)
        d.line([(182,y+6),(x,y+6),(x,y-15),(812,y-15)],color="#166b68",width=2.6)
        d.ellipse(x,y-15,4,4,"#166b68")
        d.text(x+10,y-22,high,size=17)
    d.line([(182,317),(823,317)],arrow="ok")
    d.line([(238,357),(238,349),(697,349),(697,357)])
    d.text(468,371,"240 ms · tek örnek gecikmesi",size=17,anchor="middle",weight=700)
    d.text(32,414,"KAB-03 · Her masaüstü profili ve çalışma biçiminde en az 100 olay, p95 ≤ 300 ms.",size=17,weight=700)
    d.text(32,437,"Görünmeyen elverişli olayın gecikmesi sonsuz sayılır.",size=17)
    d.note(25,453,830,84,
           "KAB-06 · Dosya saati örneği: D1 etiketi 24000 ms, ilk oynatılan örnek 24080 ms.",
           "|24080 − 24000| = 80 ms. Olayların en az %95’inde mutlak hata ≤ 150 ms.",
           "Örnekteki +220 ms, iki kaynak arasındaki yerel nota geçiş farkıdır.",size=17,fill=TEAL)
    d.write()


def physical_er():
    d = Diagram("E01", "Fiziksel varlık–ilişki", "Sahipten bulguya PostgreSQL anahtarları",
                "Fiziksel şemanın izin ve kanıt zinciri. accounts denemelere, attempts bire bir "
                "attempt_audio satırına bağlanır. analyses sesin sahibini ve süresini bileşik yabancı "
                "anahtarda taşır. evidence_windows, measurements ve findings aynı kanıt zincirindedir. "
                "Referans girişi analiz başına isteğe bağlıdır.", 581)
    tables = [
        (30,101,217,"accounts",("PK id", "sahip hesabı"),BLUE),
        (326,101,220,"attempts",("PK id", "FK owner_id"),BLUE),
        (622,101,226,"attempt_audio",("PK attempt_id", "FK attempt_id, owner_id"),BLUE),
        (622,258,226,"analyses",("PK id","FK deneme, sahip, süre"),BLUE),
        (326,258,220,"evidence_windows",("PK id","FK analiz ve analiz aralığı"),TEAL),
        (30,258,217,"measurements",("PK id","FK kanıt penceresi"),TEAL),
        (30,427,217,"findings",("PK id","FK ölçüm ve kanıt zinciri"),TEAL),
        (311,427,251,"analysis_reference_inputs",("PK/FK analysis_id","FK referans sürümü, süre"),AMBER),
        (622,427,226,"reference_versions",("PK id","FK reference_id"),AMBER),
    ]
    for x,y,w,name,attributes,fill in tables:
        d.classifier(x,y,w,name,attributes,fill=fill)
    pairs=[
        ([(247,149),(326,149)],[(256,139,"1"),(285,139,"0..*")]),
        ([(546,149),(622,149)],[(557,139,"1"),(605,139,"1")]),
        ([(735,198),(735,258)],[(744,219,"1"),(744,246,"0..*")]),
        ([(546,300),(622,300)],[(554,291,"0..*"),(603,291,"1")]),
        ([(247,300),(326,300)],[(256,291,"0..*"),(308,291,"1")]),
        ([(135,355),(135,427)],[(145,382,"1"),(145,417,"0..1")]),
        ([(735,355),(735,391),(526,391),(526,427)],[(745,377,"1"),(535,419,"0..1")]),
        ([(562,471),(622,471)],[(568,461,"0..*"),(602,461,"1")]),
        ([(418,355),(418,427)],[(379,378,"0..*"),(374,419,"0..1")]),
    ]
    for points, labels in pairs:
        d.line(points)
        for x,y,label in labels:
            d.text(x,y,label,size=16)
    d.text(30,556,"PK birincil, FK yabancı anahtardır. Şemadaki 18 tablodan kanıt yolunun çekirdeği gösterilir.",size=17)
    d.write()


def external_dfd():
    d = Diagram("E02", "Veri akışı", "Dış açıklamanın veri sınırı",
                "Yerel ölçüm ve dayanak açıklamayı besler. İzin listesi dış hizmete yalnız gerekli sayısal "
                "değerleri, sabit birimleri ve kimliksiz hedef kodunu aktarır. Dış yanıt doğrulanır. "
                "Yanıt doğrulanmazsa veya hizmet yoksa geçerli yerel ölçümden açıklama sunulur. "
                "Özel ses, yetkili oynatmada sistem içinde kullanılır.", 570)
    d.rect(26,96,559,431,"none",dashed=True)
    d.text(44,123,"VocalScope özel işlem alanı",weight=700)
    d.node(44,150,185,69,"Yerel ölçüm","ve dayanak")
    d.node(345,150,214,69,"İzin listesi","denetimi")
    d.rect(668,147,186,75,AMBER)
    d.lines(761,177,("Dış açıklama","hizmeti"),anchor="middle",weight=700,step=22)
    d.node(345,295,214,66,"Ölçüyü ve yönü","doğrula")
    d.node(345,435,214,64,"Açıklama ve","yetkili oynatma",fill=TEAL)
    d.line([(46,452),(220,452)],width=2)
    d.line([(46,491),(220,491)],width=2)
    d.line([(46,452),(46,491)],width=2)
    d.text(132,478,"Özel ses deposu",anchor="middle",weight=700)
    d.line([(229,184),(345,184)],arrow="ok")
    d.text(287,174,"ölçüm",anchor="middle",size=16)
    d.line([(559,184),(668,184)],arrow="ok")
    d.lines(607,115,("Gerekli sayı, sabit birim", "ve kimliksiz hedef kodu"),size=17,step=23)
    d.line([(761,222),(761,326),(559,326)],arrow="ok")
    d.text(654,314,"önerilen açıklama",anchor="middle",size=17)
    d.line([(452,361),(452,435)],arrow="ok")
    d.lines(471,388,("Doğrulandıysa","dış açıklama"),size=16,step=21)
    d.line([(138,219),(138,336),(318,336),(318,446),(345,446)],arrow="ok")
    d.lines(153,263,("Yanıt yoksa veya geçersizse","geçerli yerel ölçümden açıklama"),size=16,step=21)
    d.line([(220,472),(345,472)],arrow="ok")
    d.text(278,491,"yetkili kesit",anchor="middle",size=16)
    d.text(592,394,"Sınırdan yalnız izinli yük geçer.",size=17,weight=700)
    d.text(32,551,"Ölçüm yetersizse durum gösterilir. Geçerli kayıt aralığı ses deposundan dinlenebilir.",size=17)
    d.write()


if __name__ == "__main__":
    TARGET.mkdir(parents=True, exist_ok=True)
    for render in (
        use_case, activity, state_machine, classes, objects, packages, components, composite_structure,
        deployment, profile, save_sequence, listen_sequence, communication, interaction_overview, timing,
        physical_er, external_dfd,
    ):
        render()
