"""Cut the tall date numerals out of Noto Sans Khmer (its Latin at 62.5% width; SIL Open Font License) -> page/view/tall.woff2.b64.  usage: font.py path/to/NotoSansKhmer-VariableFont_wdth,wght.woff2"""
import sys,base64,io,pathlib
from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; from fontTools import subset
f=instancer.instantiateVariableFont(TTFont(sys.argv[1]),{'wdth':62.5,'wght':(100,400)}); t=io.BytesIO(); f.flavor=None; f.save(t); t.seek(0); f=TTFont(t); o=subset.Options(); o.flavor='woff2'; o.layout_features=['kern','tnum']; o.name_IDs=[0,13,14]; s=subset.Subsetter(o); s.populate(text=''.join(map(chr,range(32,127)))+'−–’°·é'); s.subset(f); f.flavor='woff2'; b=io.BytesIO(); f.save(b)
(pathlib.Path(__file__).parent/'view/tall.woff2.b64').write_text(base64.b64encode(b.getvalue()).decode()); print(len(b.getvalue()),'bytes')
