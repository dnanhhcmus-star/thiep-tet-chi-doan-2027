from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
s = (ROOT / "scripts" / "raw_flag_doan.svg").read_text(encoding="utf-8")
s = s.replace(
    '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="600" viewBox="0 0 30 20">',
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 435 495" width="435" height="495">',
)
s = s.replace('<path fill="#da0000" d="M0 0h30v20H0z"/>', "")
s = s.replace('<g transform="matrix(.021828 0 0 .021828 10.187262 4.7047338)">', "<g>")
s = s.replace(
    '<ellipse cx="208.93153" cy="294.79919" rx="184.27989" ry="184.49588" paint-order="fill markers stroke"/>',
    '<ellipse cx="208.93153" cy="294.79919" rx="184.27989" ry="184.49588" fill="none"/>',
)
s = s.replace('fill="#fff"', 'fill="#F7F3E8"')
s = s.replace("#005d35", "#B5843B").replace("#da251d", "#BF463B").replace("#fff500", "#D4A13B")
(ROOT / "assets" / "emblem-doan.svg").write_text(s, encoding="utf-8")
print("Updated assets/emblem-doan.svg")
