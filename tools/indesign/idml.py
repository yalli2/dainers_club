"""Minimal IDML writer: one page per spread, page-coordinate geometry (pt, top-left origin)."""
import zipfile, html, base64, io
from PIL import Image as PILImage

W, H = 595.276, 841.89

def esc(s): return html.escape(str(s), quote=True)

class Doc:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.colors = {}   # name -> (r,g,b)
        self.pages = []    # list of item-xml lists
        self.stories = {}  # id -> xml
        self.n = 1000
    def uid(self):
        self.n += 1; return f"u{self.n:x}"
    def color(self, hexs):
        hexs = hexs.lstrip('#').upper()
        if hexs not in self.colors:
            self.colors[hexs] = tuple(int(hexs[i:i+2], 16) for i in (0, 2, 4))
        return f"Color/c{hexs}"
    def new_page(self):
        self.pages.append([]); return len(self.pages) - 1
    def _tf(self):
        return f"1 0 0 1 0 {-self.h/2}"
    @staticmethod
    def _path(x, y, w, h):
        pts = [(x, y), (x, y+h), (x+w, y+h), (x+w, y)]
        a = "".join(f'<PathPointType Anchor="{px} {py}" LeftDirection="{px} {py}" RightDirection="{px} {py}"/>' for px, py in pts)
        return f'<Properties><PathGeometry><GeometryPathType PathOpen="false"><PathPointArray>{a}</PathPointArray></GeometryPathType></PathGeometry></Properties>'
    def rect(self, p, x, y, w, h, fill=None, stroke=None, sw=0, corner=0):
        f = self.color(fill) if fill else "Swatch/None"
        s = self.color(stroke) if stroke else "Swatch/None"
        cr = f' CornerRadius="{corner}" TopLeftCornerOption="RoundedCorner" TopRightCornerOption="RoundedCorner" BottomLeftCornerOption="RoundedCorner" BottomRightCornerOption="RoundedCorner"' if corner else ""
        self.pages[p].append(f'<Rectangle Self="{self.uid()}" ContentType="Unassigned" FillColor="{f}" StrokeColor="{s}" StrokeWeight="{sw}" ItemTransform="{self._tf()}"{cr}>{self._path(x,y,w,h)}</Rectangle>')
    def line(self, p, x1, y1, x2, y2, color, sw=0.5):
        a = "".join(f'<PathPointType Anchor="{px} {py}" LeftDirection="{px} {py}" RightDirection="{px} {py}"/>' for px, py in [(x1, y1), (x2, y2)])
        self.pages[p].append(f'<GraphicLine Self="{self.uid()}" StrokeColor="{self.color(color)}" StrokeWeight="{sw}" FillColor="Swatch/None" ItemTransform="{self._tf()}"><Properties><PathGeometry><GeometryPathType PathOpen="true"><PathPointArray>{a}</PathPointArray></GeometryPathType></PathGeometry></Properties></GraphicLine>')
    def image(self, p, x, y, w, h, path):
        im = PILImage.open(path); iw, ih = im.size
        data = base64.b64encode(open(path, 'rb').read()).decode()
        s = min(w/iw, h/ih); ox = x + (w - iw*s)/2; oy = y + (h - ih*s)/2
        self.pages[p].append(
            f'<Rectangle Self="{self.uid()}" ContentType="GraphicType" FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{self._tf()}">{self._path(x,y,w,h)}'
            f'<Image Self="{self.uid()}" ItemTransform="{s} 0 0 {s} {ox} {oy}"><Properties><Profile type="string">$ID/None</Profile><GraphicBounds Left="0" Top="0" Right="{iw}" Bottom="{ih}"/><Contents><![CDATA[{data}]]></Contents></Properties></Image></Rectangle>')
    def text(self, p, x, y, w, h, paras, inset=0, valign="TopAlign", cols=1, gutter=12, fill=None):
        """paras: list of dicts: {runs:[(text, {font,style,size,color,tracking,caps})], leading, align, before, after, indent}"""
        sid = self.uid()
        out = []
        for i, pa in enumerate(paras):
            just = {"left": "LeftAlign", "center": "CenterAlign", "right": "RightAlign", "justify": "LeftJustified"}[pa.get("align", "left")]
            attrs = f'Justification="{just}" SpaceBefore="{pa.get("before",0)}" SpaceAfter="{pa.get("after",0)}" LeftIndent="{pa.get("indent",0)}" FirstLineIndent="{pa.get("first",0)}"'
            attrs += f' Hyphenation="false" RightIndent="{pa.get("rindent",0)}"'
            if pa.get("shade"):
                attrs += (f' ParagraphShadingOn="true" ParagraphShadingTint="100"'
                          f' ParagraphShadingOffsetLeft="0" ParagraphShadingOffsetRight="0" ParagraphShadingOffsetTop="{pa.get("stop",0)}" ParagraphShadingOffsetBottom="{pa.get("sbot",0)}"'
                          ' ParagraphShadingWidth="ColumnWidth" ParagraphShadingTopOrigin="AscentTopOrigin" ParagraphShadingBottomOrigin="DescentBottomOrigin" ParagraphShadingClipToFrame="false"')
            runs = []
            for j, (t, st) in enumerate(pa["runs"]):
                cap = ' Capitalization="AllCaps"' if st.get("caps") else ""
                pos = f' Position="{st["pos"]}"' if st.get("pos") else ""
                lead = st.get("leading", pa.get("leading"))
                lp = f'<Leading type="unit">{lead}</Leading>' if lead else '<Leading type="enumeration">Auto</Leading>'
                br = "<Br/>" if (j == len(pa["runs"]) - 1 and i < len(paras) - 1) else ""
                parts = str(t).split("\n")
                content = "<Br/>".join(f"<Content>{esc(x)}</Content>" for x in parts)
                runs.append(f'<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]" FontStyle="{esc(st.get("style","Regular"))}" PointSize="{st.get("size",10)}" FillColor="{self.color(st.get("color","111111"))}" Tracking="{st.get("tracking",0)}"{cap}{pos}><Properties>{lp}<AppliedFont type="string">{esc(st.get("font","Minion Pro"))}</AppliedFont></Properties>{content}{br}</CharacterStyleRange>')
            props = f'<Properties><ParagraphShadingColor type="object">{self.color(pa["shade"])}</ParagraphShadingColor></Properties>' if pa.get("shade") else ""
            out.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/$ID/NormalParagraphStyle" {attrs}>{props}{"".join(runs)}</ParagraphStyleRange>')
        self.stories[sid] = f'<Story Self="{sid}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" FrameType="TextFrameType" StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection"/>{"".join(out)}</Story>'
        f = self.color(fill) if fill else "Swatch/None"
        self.pages[p].append(
            f'<TextFrame Self="{self.uid()}" ParentStory="{sid}" PreviousTextFrame="n" NextTextFrame="n" ContentType="TextType" FillColor="{f}" StrokeColor="Swatch/None" StrokeWeight="0" ItemTransform="{self._tf()}">{self._path(x,y,w,h)}'
            f'<TextFramePreference TextColumnCount="{cols}" TextColumnGutter="{gutter}" VerticalJustification="{valign}" FirstBaselineOffset="AscentOffset" AutoSizingType="Off"><Properties><InsetSpacing type="list"><ListItem type="unit">{inset}</ListItem><ListItem type="unit">{inset}</ListItem><ListItem type="unit">{inset}</ListItem><ListItem type="unit">{inset}</ListItem></InsetSpacing></Properties></TextFramePreference></TextFrame>')
        return sid

    def save(self, path):
        z = zipfile.ZipFile(path, 'w')
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package", compress_type=zipfile.ZIP_STORED)
        def w(name, s): z.writestr(name, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n' + s, compress_type=zipfile.ZIP_DEFLATED)
        w("META-INF/container.xml", '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>')
        cols = "".join(f'<Color Self="Color/c{k}" Model="Process" Space="RGB" ColorValue="{r} {g} {b}" ColorOverride="Normal" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="c{k}" ColorEditable="true" ColorRemovable="true" Visible="true" SwatchCreatorID="7937"/>' for k, (r, g, b) in self.colors.items())
        w("Resources/Graphic.xml", f'<idPkg:Graphic xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0"><Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" ColorOverride="Specialblack" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Black" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/><Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" ColorOverride="Specialpaper" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Paper" ColorEditable="true" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/>{cols}<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937"/><StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/></idPkg:Graphic>')
        w("Resources/Fonts.xml", '<idPkg:Fonts xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0"></idPkg:Fonts>')
        w("Resources/Styles.xml", '<idPkg:Styles xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0"><RootCharacterStyleGroup Self="u79"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" Imported="false" Name="$ID/[No character style]"/></RootCharacterStyleGroup><RootParagraphStyleGroup Self="u78"><ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" Imported="false"/><ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Name="$ID/NormalParagraphStyle" Imported="false" NextStyle="ParagraphStyle/$ID/NormalParagraphStyle" KeyboardShortcut="0 0"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn></Properties></ParagraphStyle></RootParagraphStyleGroup><RootObjectStyleGroup Self="u7a"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/><ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]"/><ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]"/></RootObjectStyleGroup></idPkg:Styles>')
        w("Resources/Preferences.xml", f'<idPkg:Preferences xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0"><DocumentPreference PageHeight="{self.h}" PageWidth="{self.w}" PagesPerDocument="1" FacingPages="false" DocumentBleedTopOffset="0" DocumentBleedBottomOffset="0" DocumentBleedInsideOrLeftOffset="0" DocumentBleedOutsideOrRightOffset="0" PageBinding="LeftToRight" AllowPageShuffle="true" ColumnDirection="Horizontal"/><ViewPreference HorizontalMeasurementUnits="Points" VerticalMeasurementUnits="Points"/></idPkg:Preferences>')
        sp = []
        for i, items in enumerate(self.pages):
            sid = f"sp{i}"
            page = f'<Page Self="pg{i}" Name="{i+1}" AppliedMaster="n" GeometricBounds="0 0 {self.h} {self.w}" ItemTransform="1 0 0 1 0 {-self.h/2}" OverrideList="" TabOrder=""><MarginPreference ColumnCount="1" ColumnGutter="12" Top="36" Bottom="36" Left="36" Right="36"/></Page>'
            w(f"Spreads/Spread_{sid}.xml", f'<idPkg:Spread xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0"><Spread Self="{sid}" PageCount="1" BindingLocation="0" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 0" ShowMasterItems="true" PageTransitionType="None">{page}{"".join(items)}</Spread></idPkg:Spread>')
            sp.append(f'<idPkg:Spread src="Spreads/Spread_{sid}.xml"/>')
        st = []
        for sid, x in self.stories.items():
            w(f"Stories/Story_{sid}.xml", f'<idPkg:Story xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0">{x}</idPkg:Story>')
            st.append(f'<idPkg:Story src="Stories/Story_{sid}.xml"/>')
        w("designmap.xml", '<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="18.0(1)" ?><Document xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="18.0" Self="d" StoryList="' + " ".join(self.stories) + '" ZeroPoint="0 0" ActiveLayer="ly1" CMYKProfile="U.S. Web Coated (SWOP) v2" RGBProfile="sRGB IEC61966-2.1" SolidColorIntent="UseColorSettings" AfterBlendingIntent="UseColorSettings" DefaultImageIntent="UseColorSettings" RGBPolicy="PreserveEmbeddedProfiles" CMYKPolicy="CombinationOfPreserveAndSafeCmyk" AccurateLABSpots="false">'
          '<Language Self="Language/$ID/English%3a USA" Name="$ID/English: USA" SingleQuotes="‘’" DoubleQuotes="“”" PrimaryLanguageName="$ID/English" SublanguageName="$ID/USA" Id="269" HyphenationVendor="Hunspell" SpellingVendor="Hunspell"/>'
          '<idPkg:Graphic src="Resources/Graphic.xml"/><idPkg:Fonts src="Resources/Fonts.xml"/><idPkg:Styles src="Resources/Styles.xml"/><idPkg:Preferences src="Resources/Preferences.xml"/>'
          '<Layer Self="ly1" Name="Layer 1" Visible="true" Locked="false" IgnoreWrap="false" ShowGuides="true" LockGuides="false" UI="true" Expendable="true" Printable="true"/>'
          + "".join(sp) + f'<Section Self="sec1" Length="{len(self.pages)}" Name="" ContinueNumbering="true" IncludeSectionPrefix="false" PageNumberStyle="Arabic" PageStart="pg0" SectionPrefix="" Marker=""/>' + "".join(st) + '</Document>')
        z.close()
