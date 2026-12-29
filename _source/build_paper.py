"""Builds _source/paper.html (journal style, two columns) from abstract.txt and stats.json.
Print it with:  python html_to_pdf.py paper.html ../docs/Information_Security_Full_Paper.pdf"""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, 'stats.json'), encoding='utf-8'))
ABSTRACT = open(os.path.join(HERE, 'abstract.txt'), encoding='utf-8').read().strip()
AV, BD, ST, CASE = S['avalanche'], S['birthday'], S['storage'], S['case']
TM, ROWS = ST['timing'], ST['rows']
DARK, RED, ROSE, BLUSH, INK, GRID = '#7a0c1e', '#c4162f', '#ec7b8a', '#fde4e7', '#33141a', '#efd3d7'


def dur(y):
    """Years -> readable duration, two or three significant figures."""
    if y < 1: return f'{y * 365.25:.1f} days'
    def sig(v): return f'{float(f"{v:.2g}"):,.0f}' if v >= 10 else f'{v:.1f}'
    for lim, div, unit in ((1e6, 1, ''), (1e9, 1e6, ' million'), (1e12, 1e9, ' billion'), (1e99, 1e12, ' trillion')):
        if y < lim: return f'{sig(y / div)}{unit} years'


slow_p = f"{round(ST['slow_pbkdf2'], -3):,.0f}"
slow_s = f"{round(ST['slow_scrypt'], -3):,.0f}"
# the abstract is written by hand, so stop if its numbers ever drift away from the computed ones
for needed in (f"{AV['sha256']['pct']:.1f}%", f"{AV['checksum']['pct']:.1f}%", f"{AV['sha256']['n']:,} trials",
               f"{sum(b['n'] for b in BD):,} collision", f'{slow_p} times', dur(ROWS[0]['sha256_years']), dur(ROWS[0]['pbkdf2_years'])):
    assert needed in ABSTRACT, f'abstract.txt is out of date: expected "{needed}"'


# ---------------------------------------------------------------- figures (inline SVG)
def svg(w, h, body):
    return (f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" font-family="Arial, sans-serif" '
            f'font-size="9" fill="{INK}">{body}</svg>')


def line(x1, y1, x2, y2, c=INK, w=.8, extra=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {extra}/>'


def text(x, y, t, a='middle', extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" {extra}>{t}</text>'


def fig_csf():
    cx, cy, R, r = 170, 122, 104, 47
    outer = [('Identify', 'know your assets'), ('Protect', 'prevent harm'), ('Detect', 'notice attacks'),
             ('Respond', 'contain them'), ('Recover', 'restore service')]
    b = ''
    for i, (n, d) in enumerate(outer):
        a0, a1 = (-90 - 36 + i * 72 + 1.2) * math.pi / 180, (-90 + 36 + i * 72 - 1.2) * math.pi / 180
        p = lambda q, a: f'{cx + q * math.cos(a):.1f},{cy + q * math.sin(a):.1f}'
        fill = RED if i % 2 == 0 else DARK
        if i == 4: fill = '#9c1127'
        b += f'<path d="M{p(R, a0)} A{R},{R} 0 0 1 {p(R, a1)} L{p(r + 3, a1)} A{r + 3},{r + 3} 0 0 0 {p(r + 3, a0)} z" fill="{fill}"/>'
        am = (a0 + a1) / 2
        x, y = cx + (R + r + 3) / 2 * math.cos(am), cy + (R + r + 3) / 2 * math.sin(am)
        b += text(x, y, n, extra='font-weight="bold" font-size="10.5" fill="white"') + text(x, y + 10, d, extra='font-size="6.6" fill="white"')
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BLUSH}" stroke="{DARK}"/>'
    b += text(cx, cy - 1, 'Govern', extra=f'font-weight="bold" font-size="13" fill="{DARK}"') + text(cx, cy + 12, 'set and check policy', extra='font-size="7.4"')
    return svg(340, 236, b)


def fig_timeline():
    ev = [('Mar 8', 'Public warning', 'about Struts flaw'), ('Mar 10', 'Portal scanned,', 'flaw found by attackers'), ('May 13', 'Data theft', 'begins'),
          ('Jul 29', 'Certificate replaced,', 'attack noticed'), ('Jul 30', 'Portal taken', 'offline'), ('Sep 7', 'Public', 'announcement')]
    b = line(28, 78, 318, 78, ROSE, 3) + line(28 + 2 * 57, 78, 28 + 3 * 57, 78, DARK, 6)
    for i, (d, a, c) in enumerate(ev):
        x, up = 28 + i * 57, i % 2 == 0
        b += line(x, 78, x, 52 if up else 104, ROSE) + f'<circle cx="{x}" cy="78" r="5.5" fill="{RED}" stroke="white" stroke-width="1.5"/>'
        y = 26 if up else 115
        b += text(x, y, d, extra=f'font-weight="bold" font-size="10" fill="{DARK}"') + text(x, y + 10, a, extra='font-size="7.3"') + text(x, y + 19, c, extra='font-size="7.3"')
    b += text(28 + 2.5 * 57, 71, 'about 76 days', extra=f'font-size="7.6" font-weight="bold" fill="{DARK}"')
    return svg(346, 142, b)


def fig_avalanche():
    e, c = AV['hist']['edges'], AV['hist']['counts']
    x0, x1, y0, y1, top = 42, 330, 14, 150, 1200
    X = lambda v: x0 + (v - 96) / 64 * (x1 - x0)
    Y = lambda v: y1 - v / top * (y1 - y0)
    b = ''
    for v in range(0, 1201, 300): b += line(x0, Y(v), x1, Y(v), GRID, .6) + text(x0 - 4, Y(v) + 3, f'{v:,}', 'end')
    for a, n in zip(e, c): b += f'<rect x="{X(a - .5) + .5:.1f}" y="{Y(n):.1f}" width="{X(4) - X(0) - 1:.1f}" height="{y1 - Y(n):.1f}" fill="{ROSE}"/>'
    N = AV['sha256']['n']
    pts = ' '.join(f'{X(v / 4):.1f},{Y(N * 4 * math.exp(-((v / 4 - 128) / 8) ** 2 / 2) / (8 * math.sqrt(2 * math.pi))):.1f}' for v in range(4 * 97, 4 * 159))
    b += f'<polyline points="{pts}" fill="none" stroke="{DARK}" stroke-width="1.6"/>' + line(x0, y1, x1, y1)
    for v in range(96, 161, 8): b += line(X(v), y1, X(v), y1 + 3) + text(X(v), y1 + 12, v)
    b += text((x0 + x1) / 2, y1 + 25, 'Output bits changed (out of 256)', extra='font-size="9.5"')
    b += f'<text transform="rotate(-90 10 {(y0 + y1) / 2})" x="10" y="{(y0 + y1) / 2}" text-anchor="middle" font-size="9.5">Trials</text>'
    b += f'<rect x="48" y="18" width="8" height="8" fill="{ROSE}"/>' + text(60, 25.5, 'measured', 'start') + line(48, 36, 56, 36, DARK, 1.6) + text(60, 39, 'expected', 'start')
    return svg(340, 180, b)


def fig_birthday():
    x0, x1, y0, y1 = 48, 325, 12, 150
    X = lambda v: x0 + (v - 14) / 16 * (x1 - x0)
    Y = lambda v: y1 - (math.log10(v) - 2) / 3 * (y1 - y0)
    b = ''
    for v in (100, 1000, 10000, 100000): b += line(x0, Y(v), x1, Y(v), GRID, .6) + text(x0 - 4, Y(v) + 3, f'{v:,}', 'end')
    th = lambda k: math.sqrt(math.pi / 2 * 2 ** k)
    b += line(X(14.5), Y(th(14.5)), X(29.5), Y(th(29.5)), DARK, 1.4, 'stroke-dasharray="4,3"') + line(x0, y1, x1, y1)
    for r in BD:
        b += line(X(r['bits']), y1, X(r['bits']), y1 + 3) + text(X(r['bits']), y1 + 12, r['bits'])
        b += f'<circle cx="{X(r["bits"]):.1f}" cy="{Y(r["mean"]):.1f}" r="4.5" fill="{RED}" stroke="white"/>'
        b += text(X(r['bits']) + 7, Y(r['mean']) + 11, f"{r['mean']:,.0f}", 'start', f'font-weight="bold" fill="{DARK}"')
    b += text((x0 + x1) / 2, y1 + 25, 'Digest length (bits)', extra='font-size="9.5"')
    b += f'<text transform="rotate(-90 9 {(y0 + y1) / 2})" x="9" y="{(y0 + y1) / 2}" text-anchor="middle" font-size="9.5">Hashes until a collision</text>'
    b += f'<circle cx="60" cy="21" r="4" fill="{RED}"/>' + text(68, 24, 'measured mean (300 searches)', 'start') + line(54, 34, 66, 34, DARK, 1.4, 'stroke-dasharray="4,3"') + text(68, 37, 'birthday-bound prediction', 'start')
    return svg(340, 180, b)


def fig_storage():
    x0, x1 = 88, 268
    X = lambda y: x0 + (math.log10(y * 365.25) + 0.3) / 15 * (x1 - x0)          # log scale in days
    b, y = '', 18
    for r in ROWS[:3]:
        b += text(x0 - 6, y + 18, r['name'], 'end', 'font-size="8"')
        for k, c in (('sha256', ROSE), ('pbkdf2', RED), ('scrypt', DARK)):
            v = r[k + '_years']
            b += f'<rect x="{x0}" y="{y}" width="{X(v) - x0:.1f}" height="9" rx="1.5" fill="{c}"/>' + text(X(v) + 3, y + 7.5, dur(v), 'start', 'font-size="7.6"')
            y += 11
        y += 10
    b += line(x0, 12, x0, y - 4)
    for i, (n, c) in enumerate((('SHA-256', ROSE), ('PBKDF2', RED), ('scrypt', DARK))):
        b += f'<rect x="{90 + i * 70}" y="{y + 4}" width="8" height="8" fill="{c}"/>' + text(102 + i * 70, y + 11.5, n, 'start')
    return svg(340, y + 18, b)


def fig(n, body, cap): return f'<figure>{body}<figcaption>Figure {n}: {cap}</figcaption></figure>'


def table(n, cap, head, rows, note='', cls=''):
    return (f'<div class="tbl"><table class="{cls}"><caption>Table {n}: {cap}</caption><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>'
            + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table>' + (f'<p class="note">{note}</p>' if note else '') + '</div>')


NAMES = dict(checksum='Checksum (32-bit)', md5='MD5 (128-bit)', sha256='SHA-256 (256-bit)')
T_av = [[NAMES[k], f"{AV[k]['mean']:.1f}", f"{AV[k]['pct']:.1f}%", f"{AV[k]['sd']:.2f}", f"{AV[k]['min']}–{AV[k]['max']}"] for k in NAMES]
T_bd = [[r['bits'], f"{r['space']:,}", f"{r['theory']:,.0f}", f"{r['mean']:,.0f}", f"{r['ratio']:.2f}"] for r in BD]
T_st = [[r['name'], f"{r['bits']:.1f}", dur(r['sha256_years']), dur(r['pbkdf2_years']), dur(r['scrypt_years'])] for r in ROWS]
last = BD[-1]
z28 = (last['mean'] - last['theory']) / last['se']
demo = AV['demo']

REFS = """Adams, A., &amp; Sasse, M. A. (1999). Users are not the enemy. <i>Communications of the ACM, 42</i>(12), 40–46.
Anderson, R. (2020). <i>Security engineering: A guide to building dependable distributed systems</i> (3rd ed.). Wiley.
Bonneau, J. (2012). The science of guessing: Analyzing an anonymized corpus of 70 million passwords. In <i>2012 IEEE Symposium on Security and Privacy</i> (pp. 538–552). IEEE.
Diffie, W., &amp; Hellman, M. E. (1976). New directions in cryptography. <i>IEEE Transactions on Information Theory, 22</i>(6), 644–654.
Federal Trade Commission. (2019, July 22). <i>Equifax to pay $575 million as part of settlement with FTC, CFPB, and states related to 2017 data breach</i> [Press release].
Feistel, H. (1973). Cryptography and computer privacy. <i>Scientific American, 228</i>(5), 15–23.
Kerckhoffs, A. (1883). La cryptographie militaire. <i>Journal des sciences militaires, 9</i>, 5–38.
Morris, R., &amp; Thompson, K. (1979). Password security: A case history. <i>Communications of the ACM, 22</i>(11), 594–597.
National Institute of Standards and Technology. (2015). <i>Secure hash standard (SHS)</i> (FIPS PUB 180-4).
National Institute of Standards and Technology. (2024). <i>The NIST Cybersecurity Framework (CSF) 2.0</i> (NIST CSWP 29). https://doi.org/10.6028/NIST.CSWP.29
National Institute of Standards and Technology. (2025). <i>Digital identity guidelines: Authentication and authenticator management</i> (NIST SP 800-63B-4).
OWASP Foundation. (n.d.). <i>Password storage cheat sheet</i>. OWASP Cheat Sheet Series. Retrieved December 23, 2026.
Percival, C. (2009). Stronger key derivation via sequential memory-hard functions. Paper presented at BSDCan 2009, Ottawa, Canada.
Rivest, R. L., Shamir, A., &amp; Adleman, L. (1978). A method for obtaining digital signatures and public-key cryptosystems. <i>Communications of the ACM, 21</i>(2), 120–126.
Rose, S., Borchert, O., Mitchell, S., &amp; Connelly, S. (2020). <i>Zero trust architecture</i> (NIST SP 800-207). National Institute of Standards and Technology.
Saltzer, J. H., &amp; Schroeder, M. D. (1975). The protection of information in computer systems. <i>Proceedings of the IEEE, 63</i>(9), 1278–1308.
Shannon, C. E. (1949). Communication theory of secrecy systems. <i>Bell System Technical Journal, 28</i>(4), 656–715.
Stevens, M., Bursztein, E., Karpman, P., Albertini, A., &amp; Markov, Y. (2017). The first collision for full SHA-1. In <i>Advances in Cryptology – CRYPTO 2017</i>. Springer.
U.S. Government Accountability Office. (2018). <i>Data protection: Actions taken by Equifax and federal agencies in response to the 2017 breach</i> (GAO-18-559).
Wang, X., &amp; Yu, H. (2005). How to break MD5 and other hash functions. In <i>Advances in Cryptology – EUROCRYPT 2005</i> (pp. 19–35). Springer.
Webster, A. F., &amp; Tavares, S. E. (1986). On the design of S-boxes. In <i>Advances in Cryptology – CRYPTO ’85</i> (pp. 523–534). Springer.""".split('\n')

html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Information Security: How Digital Trust Is Built, Broken, and Repaired</title>
<style>
@page {{ size:A4; margin:20mm 17mm 18mm 17mm;
  @top-left {{ content:"Information Security: How Digital Trust Is Built, Broken, and Repaired"; font:italic 8.5pt 'Times New Roman'; color:#555; }}
  @top-right {{ content:"柯詩涵 · s25101328"; font:8.5pt 'Times New Roman','Microsoft JhengHei'; color:#555; }}
  @bottom-center {{ content:counter(page); font:bold 9pt 'Times New Roman'; }} }}
@page :first {{ @top-left {{ content:"Course Research Paper · Information Security"; }} @top-right {{ content:"December 2026"; }} }}
html {{ font-family:'Times New Roman','Microsoft JhengHei',serif; font-size:10.4pt; color:#111; }} body {{ margin:0; }}
.title-block {{ text-align:center; margin:8mm 0 5mm; }} h1 {{ font-size:21pt; margin:0 0 6mm; color:{DARK}; line-height:1.2; }} h1 .sub {{ font-size:13.5pt; font-weight:normal; font-style:italic; }}
.author {{ font-size:13pt; font-weight:bold; }} .affil {{ font-size:10pt; margin-top:1.5mm; }} .dates {{ font-size:9pt; margin-top:4mm; color:#333; }}
.abstract {{ margin:6mm 9mm 4mm; font-size:9.8pt; text-align:justify; line-height:1.45; }} .abstract b, .keywords b {{ color:{DARK}; }} .keywords {{ margin:0 9mm 7mm; font-size:9.8pt; }}
.cols {{ column-count:2; column-gap:7mm; text-align:justify; line-height:1.42; hyphens:auto; }}
h2 {{ font-size:13.5pt; text-align:center; margin:5mm 0 3mm; color:{DARK}; break-after:avoid; }} h3 {{ font-size:10.8pt; margin:3.5mm 0 1.5mm; break-after:avoid; text-align:left; }}
p {{ margin:0 0 1.6mm; text-indent:2em; orphans:2; widows:2; }} p.ni {{ text-indent:0; }}
ol.obj, ul.lst {{ margin:1mm 0 2mm; padding-left:6mm; }} ol.obj li, ul.lst li {{ margin-bottom:1mm; }}
figure {{ margin:3mm 0; break-inside:avoid; text-align:center; }} figure svg {{ width:100%; height:auto; }} figcaption {{ font-size:9pt; margin-top:1mm; }}
.eq {{ text-align:center; margin:2mm 0; font-style:italic; break-inside:avoid; }} .eq .n {{ float:right; font-style:normal; }}
.tbl {{ break-inside:avoid; }} table {{ border-collapse:collapse; width:100%; font-size:8.6pt; margin:1mm 0 3mm; line-height:1.3; }}
caption {{ caption-side:top; text-align:left; font-size:9pt; margin-bottom:1mm; }} th, td {{ padding:1.1mm 1mm; text-align:center; hyphens:manual; }}
thead tr {{ border-top:1.4pt solid #000; border-bottom:.6pt solid #000; }} tbody tr:last-child {{ border-bottom:1.4pt solid #000; }}
td:first-child, th:first-child {{ text-align:left; }} table.txt td, table.txt th {{ text-align:left; vertical-align:top; }} table.txt td:first-child {{ font-weight:bold; }}
.note {{ font-size:8.3pt; color:#333; text-indent:0; margin-top:-2mm; margin-bottom:3mm; }}
.box {{ border:.6pt solid {RED}; background:#fff4f5; padding:2mm 3mm; margin:2mm 0 3mm; break-inside:avoid; font-size:9.2pt; }} .box p {{ text-indent:0; }} code {{ font-family:Consolas,monospace; font-size:7.6pt; word-break:break-all; }}
sup {{ line-height:0; font-size:70%; }}
.refs {{ font-size:9pt; line-height:1.35; padding-left:5mm; text-align:left; hyphens:manual; overflow-wrap:anywhere; }} .refs li {{ margin-bottom:1.4mm; }}
</style></head><body>
<div class="title-block"><h1>Information Security:<br>How Digital Trust Is Built, Broken, and Repaired<br><span class="sub">Cryptographic Foundations, a Breach Analysis, and Three Reproducible Experiments</span></h1>
<div class="author">柯詩涵</div><div class="affil">Student ID: s25101328</div><div class="dates">(Course research paper · Submitted: December 2026)</div></div>
<div class="abstract"><b>Abstract:</b> {ABSTRACT}</div>
<div class="keywords"><b>Keywords:</b> information security, cryptography, hash functions, password storage, NIST Cybersecurity Framework, data breach</div>
<div class="cols">

<h2>I. Introduction</h2>
<p>A student who logs in to a university portal, pays for lunch with a phone, and sends a private message has trusted at least three information systems before the afternoon begins. None of these systems can be inspected by the person who uses them. The student cannot see how the password is stored, whether the payment message was changed on the way, or who can read the chat records. Information security is the discipline that makes this kind of blind trust reasonable. It protects information and information systems against people who want to read, change, or destroy what they should not.</p>
<p>Two very different kinds of work meet in this field. One is mathematical: designing ciphers, hash functions, and signatures whose strength can be measured. The other is organizational: keeping lists up to date, installing updates, watching logs, and deciding who is responsible. Popular accounts of security usually show the first kind, with secret codes and brilliant code breakers. Reports about real incidents usually describe the second kind. This contrast is the starting point of the paper.</p>
<p>The paper asks two questions. Why do real systems fail? And what can cryptography actually guarantee? To answer them, it combines a review of the literature with one well-documented breach and three small experiments that any reader can repeat. The paper has the following objectives:</p>
<ol class="obj"><li>To explain the goals of information security and the history of the ideas behind it.</li>
<li>To describe, in plain language, what encryption, hash functions, and digital signatures do.</li>
<li>To present the NIST Cybersecurity Framework 2.0 as a tool for analyzing how an organization manages security.</li>
<li>To apply the framework to the 2017 Equifax breach, using the findings of an official investigation.</li>
<li>To test three basic properties of hash functions and password storage by experiment, and to compare the results with theory.</li></ol>

<h2>II. Literature Review</h2>
<h3>1. The Goals of Information Security</h3>
<p>Most textbooks begin with three goals. <b>Confidentiality</b> means that information is available only to people who are allowed to see it. <b>Integrity</b> means that information is accurate and has not been changed without permission. <b>Availability</b> means that authorized people can use the information when they need it. Two further goals matter whenever people deal with each other at a distance: <b>authenticity</b>, which means that a message or user really is who it claims to be, and <b>non-repudiation</b>, which means that a sender cannot later deny having sent a message.</p>
<p>The goals can conflict. Locking an account after three wrong passwords protects confidentiality, but it also lets a stranger block the real owner, which harms availability. Security is therefore not a single quantity to be maximized. It is a set of choices about which harm matters most in a given situation (Anderson, 2020). Table 1 connects each goal to an everyday threat and to the technique most often used against it.</p>
{table(1, 'Security goals, threats, and typical techniques', ['Goal', 'Example threat', 'Technique'], [
 ['Confidentiality', 'Someone reads traffic on public Wi-Fi', 'Encryption'],
 ['Integrity', 'A file is changed during download', 'Hash function, message authentication code'],
 ['Availability', 'Ransomware locks the records', 'Backups, spare capacity'],
 ['Authenticity', 'A false website copies a bank', 'Certificates, multi-factor login'],
 ['Non-repudiation', 'A buyer denies placing an order', 'Digital signature']], cls='txt')}
<h3>2. From Secret Methods to Public Ones</h3>
<p>For most of history, people protected messages by hiding the method. Auguste Kerckhoffs (1883) argued for the opposite. A military cipher, he wrote, should not depend on the secrecy of the system, and it should be able to fall into enemy hands without causing trouble. Only the key should be secret. This rule, now called Kerckhoffs’s principle, is the reason modern algorithms are published and attacked in public before anyone relies on them.</p>
<p>Claude Shannon (1949) gave the field a mathematical basis. He proved that perfect secrecy is possible, but only when the key is random, is never reused, and is at least as long as the message. Because such keys are impractical for daily use, practical ciphers aim for a weaker but still useful promise: breaking them should require more computing effort than any attacker can afford.</p>
<p>One difficulty remained. Two people who had never met still needed a shared key. Whitfield Diffie and Martin Hellman (1976) showed how two parties can agree on a secret over a public channel, and Rivest, Shamir, and Adleman (1978) published RSA, a practical system in which the key that locks a message differs from the key that opens it. These ideas made it possible to shop and bank with strangers over an open network. In the same period, Saltzer and Schroeder (1975) described design principles for computer systems, including <i>least privilege</i>: every program and user should have only the access needed for the job. As Section IV shows, this old advice still explains modern failures.</p>
<h3>3. Three Building Blocks</h3>
<p><b>Encryption</b> turns readable plaintext into ciphertext with the help of a key. In symmetric encryption, such as the Advanced Encryption Standard (AES), the same key locks and unlocks the data. It is fast and suits large amounts of data. In public-key encryption, a public key locks and a private key unlocks. It is slower, so real systems normally use it only to agree on or protect a symmetric key.</p>
<p><b>Hash functions</b> turn an input of any length into a short, fixed-length value called a digest. SHA-256, defined in a U.S. federal standard, always produces 256 bits (NIST, 2015). There is no key and no way to “decrypt” a digest. A good cryptographic hash function has three properties: it is infeasible to find an input that gives a chosen digest, to find a second input that matches a given one, or to find any two inputs that collide. A digest can therefore act as a fingerprint of a file.</p>
<p><b>Digital signatures</b> combine the two ideas. The signer hashes a document and processes the digest with a private key. Anyone who has the public key can check the result. If the document changes by even one character, the check fails. Signatures support integrity, authenticity, and non-repudiation at once, and they are the basis of the certificates behind the padlock symbol in a browser.</p>
<h3>4. When Hash Functions Break</h3>
<p>Algorithms age. MD5 was used for many years until Wang and Yu (2005) showed how to find collisions quickly. SHA-1 followed: Stevens and colleagues (2017) published two different PDF files with the same SHA-1 digest. These events did not surprise specialists, who had recommended moving to stronger functions in advance. They show an important habit of the field. Weaknesses are announced publicly, and users are expected to replace old algorithms before attacks become practical. Organizations that do not know which algorithms and software they use cannot follow this advice.</p>
<h3>5. Passwords and People</h3>
<p>Morris and Thompson (1979) described how early Unix systems moved from storing readable passwords to storing slow, salted hashes. A <i>salt</i> is a random value added to each password so that two people with the same password get different digests, and so that attackers cannot prepare one table for everybody. Their paper already identified the central weakness: people choose passwords that are easy to guess. Bonneau (2012) confirmed this at scale by studying the anonymized passwords of about 70 million users.</p>
<p>Blaming users has not helped. Adams and Sasse (1999) found that people often break rules because the rules do not fit their work. Current NIST guidelines take this seriously. They require at least 15 characters when a password is the only factor, forbid forced mixtures of character types and regular forced changes, require new passwords to be checked against a list of common or stolen ones, and require storage as a salted, purpose-built password hash (NIST, 2025). The burden moves from the memory of the user to the design of the system.</p>

<h2>III. An Analysis Framework: NIST CSF 2.0</h2>
<h3>1. The Six Functions</h3>
<p>Cryptography explains what a tool can do. It does not say who installs the tool, checks it, or repairs it. For that, a management framework is needed. This paper uses the Cybersecurity Framework 2.0, published by the U.S. National Institute of Standards and Technology in February 2024 and written for organizations of any size or sector (NIST, 2024). It groups security work into six functions, shown in Figure 1.</p>
{fig(1, fig_csf(), 'The six functions of the NIST Cybersecurity Framework 2.0 (drawn by the author)')}
<ul class="lst"><li><b>Govern:</b> set the strategy, roles, and policies, and check that they are followed.</li>
<li><b>Identify:</b> know the hardware, software, data, and suppliers, and the risks to them.</li>
<li><b>Protect:</b> use safeguards such as access control, training, updates, and encryption.</li>
<li><b>Detect:</b> find possible attacks quickly through monitoring.</li>
<li><b>Respond:</b> contain an incident, analyze it, and communicate about it.</li>
<li><b>Recover:</b> restore services and learn from the event.</li></ul>
<p>Govern is placed in the center because it guides the other five. It was added as a separate function in version 2.0. The functions are not steps that happen once. They run at the same time, and a weakness in one of them reduces the value of the others.</p>
<h3>2. How the Framework Is Used Here</h3>
<p>The analysis in Section IV asks one question for each function: <i>what did the organization need to do, and what actually happened?</i> Only facts reported by official sources are used. The method has a clear limit. It looks back at a known failure, so it can show where controls were missing, but it cannot prove that a different decision would have prevented the breach.</p>

<h2>IV. Case Analysis: The 2017 Equifax Breach</h2>
<h3>1. What Happened</h3>
<p>Equifax is one of the largest consumer credit reporting companies in the United States. It holds names, birth dates, addresses, and Social Security numbers, usually without any direct choice by the people concerned. The following account is based on the investigation of the U.S. Government Accountability Office (GAO, 2018).</p>
<p>In March 2017 a serious flaw in Apache Struts, a widely used software package for building web applications, was announced publicly. Two days after the official warning, unidentified people scanned Equifax’s systems and found that its online dispute portal had the flaw. On May 13, attackers began to take data. They found a store of unencrypted usernames and passwords, used them to enter further databases, and ran approximately 9,000 queries. They removed the results in small pieces through encrypted connections, so the theft looked like normal web traffic. It lasted for about 76 days (Figure 2).</p>
{fig(2, fig_timeline(), 'Timeline of the 2017 Equifax breach (dates from GAO, 2018; not drawn to scale)')}
<p>Equifax owned a tool that should have inspected this traffic. The tool did not work because a digital certificate had expired about ten months before the breach. On July 29, staff replaced the certificate during a routine check, the inspection started again, and suspicious commands became visible almost at once. The portal was taken offline the next day. The public was told on September 7, {CASE['days_found_to_public']} days after the discovery. At least 145.5 million people were affected. In 2019 the company agreed to pay at least $575 million, and potentially up to $700 million, in a settlement with U.S. authorities (Federal Trade Commission, 2019).</p>
<h3>2. Reading the Case Through the Framework</h3>
{table(2, 'The Equifax breach mapped to the six CSF functions', ['Function', 'What was needed', 'What happened'], [
 ['Govern', 'Someone checks that urgent orders are carried out', 'The security team ordered a patch within 48 hours; no one confirmed that it was done'],
 ['Identify', 'A complete list of software and contacts', 'The warning went to an outdated list; a later scan missed the portal'],
 ['Protect', 'Separated databases, protected credentials, limits on queries', 'Databases were not segmented; passwords were stored unencrypted; queries were unlimited'],
 ['Detect', 'Working inspection of traffic', 'An expired certificate left the tool blind for about ten months'],
 ['Respond', 'Fast containment and clear notice', 'Portal closed after one day; public told after about six weeks'],
 ['Recover', 'Repair and lessons learned', 'New controls, credit monitoring, and a settlement of at least $575 million']],
 'Sources: GAO (2018); the 48-hour order and the settlement are from the Federal Trade Commission (2019). The assignment to functions is the author’s.', 'txt')}
<p>Table 2 suggests three observations. First, the failures form a chain. A patch would have closed the door. Segmentation could have kept the attackers in one room. Protected credentials could have denied them the other keys. Working inspection could have raised an alarm early. Several separate controls failed at the same time, and each failure made the next step easier for the attackers.</p>
<p>Second, the chain is ordinary. The causes were a contact list, a certificate date, and a missing check. No cipher was broken. The attackers even used encryption themselves, to hide. Encryption protects whoever holds the keys, not whoever deserves protection.</p>
<p>Third, the time available was short at the start and long afterward. The scan came {CASE['days_notice_to_scan']} days after the warning, so patching “next month” was already too slow. Yet {CASE['days_notice_to_theft']} days passed between the warning and the first theft, and another 76 or so until discovery. There were many days on which a routine check could have changed the result.</p>

<h2>V. Three Experiments</h2>
<h3>1. Purpose and Method</h3>
<p>The case raises the opposite question. If management was the weak part, how strong is the mathematics? Three experiments test properties that the literature describes. They use real computations, not simulated people or invented survey data. The program is written in Python with only the standard library, and it is included with this paper’s website files as <code>_source/experiments.py</code>. Experiments 1 and 2 use a fixed random seed ({S['seed']}), so every run gives the same numbers. Experiment 3 measures time, so its results depend on the computer.</p>
<h3>2. Experiment 1: The Avalanche Effect</h3>
<p>A good hash function should hide any similarity between inputs. Feistel (1973) used the word <i>avalanche</i> for this behavior in ciphers, and Webster and Tavares (1986) made it precise: when one input bit changes, each output bit should change with probability one half. For an output of <i>n</i> bits, the number of changed bits should then follow a binomial distribution with</p>
<div class="eq">mean = n / 2, &nbsp; SD = √n / 2 <span class="n">(1)</span></div>
<p class="ni">For SHA-256 this gives a mean of 128 and a standard deviation of 8.</p>
<p>In each of {AV['sha256']['n']:,} trials, a random 32-byte message was created, one randomly chosen bit was flipped, and both versions were processed by three functions: SHA-256, the older MD5, and a simple checksum that adds up the byte values.</p>
{table(3, 'Output bits changed after flipping one input bit', ['Function', 'Mean bits', 'Share', 'SD', 'Range'], T_av, f"Note: n = {AV['sha256']['n']:,} trials per function. The ideal share is 50%.")}
{fig(3, fig_avalanche(), f"Bits changed in SHA-256 output over {AV['sha256']['n']:,} trials, compared with the expected binomial distribution")}
<p>Table 3 and Figure 3 show close agreement with equation (1). SHA-256 changed {AV['sha256']['mean']:.1f} bits on average, with a standard deviation of {AV['sha256']['sd']:.2f}. No trial changed fewer than {AV['sha256']['min']} bits. The checksum changed only {AV['checksum']['mean']:.1f} of its 32 bits, so similar inputs gave similar outputs. A checksum can catch an accident, but it cannot stop a person who wants to hide a change.</p>
<div class="box"><p><b>Example.</b> “{demo['a']}” and “{demo['b']}” differ in one character. Their SHA-256 digests differ in {demo['bits']} of 256 bits:</p><p><code>{demo['da']}</code></p><p><code>{demo['db']}</code></p></div>
<p>The MD5 row carries a warning. MD5 reached {AV['md5']['pct']:.1f}%, which is as good as SHA-256, although it has been broken since 2005. A strong avalanche effect is necessary for a secure hash function, but it does not prove that a function is secure. Passing a simple test is not the same as resisting a skilled attacker.</p>
<h3>3. Experiment 2: The Birthday Bound</h3>
<p>In a room of only 23 people, the chance that two share a birthday is about one half, because the number of <i>pairs</i> grows much faster than the number of people. Hash functions face the same effect. If a digest has <i>b</i> bits, a collision is expected after about</p>
<div class="eq">E ≈ √(π/2 · 2<sup>b</sup>) <span class="n">(2)</span></div>
<p class="ni">hashes, not after 2<sup>b</sup>. To observe this, SHA-256 digests were shortened to 16, 20, 24, and 28 bits. For each length, {BD[0]['n']} independent searches counted how many hashes were computed before two different inputs gave the same shortened digest.</p>
{table(4, 'Hashes computed until the first collision', ['Bits', 'Possible outputs', 'Predicted', 'Measured mean', 'Ratio'], T_bd, f"Note: {BD[0]['n']} searches per row. Ratio = measured ÷ predicted.")}
{fig(4, fig_birthday(), 'Measured and predicted effort to find a collision (logarithmic vertical axis)')}
<p>The measured means stay within {max(abs(r['ratio'] - 1) for r in BD) * 100:.0f}% of the prediction (Table 4, Figure 4). The largest gap is at 28 bits, where the mean of {last['mean']:,.0f} is {z28:.1f} standard errors above the predicted {last['theory']:,.0f}. That is more than usual for a single comparison, but it is less remarkable as the largest of four, and it does not change the pattern: adding four bits multiplies the effort by about four, not by sixteen.</p>
<p>The practical meaning is that a digest gives only half of its length as protection against collisions. A 28-bit digest has more than 268 million possible values, yet a collision appeared after about 22,000 attempts. The full 256 bits of SHA-256 would require about 2<sup>128</sup> attempts, which is far beyond any computer. This is why modern digests look longer than necessary.</p>
<h3>4. Experiment 3: The Cost of One Guess</h3>
<p>When a password database is stolen, the attacker can guess offline, without any limit on attempts. The defender’s remaining protection is the time needed for each guess. Three ways of storing the same salted password were timed on one ordinary Windows computer: a single SHA-256; PBKDF2 with 600,000 rounds of HMAC-SHA-256; and scrypt with N = 2<sup>17</sup>, r = 8, p = 1, a function that also requires a large amount of memory (Percival, 2009). The last two settings are those recommended by the OWASP Foundation (n.d.).</p>
<p>The median time for one guess was {TM['sha256']['median'] * 1e6:.1f} microseconds for SHA-256, {TM['pbkdf2']['median']:.2f} seconds for PBKDF2, and {TM['scrypt']['median']:.2f} seconds for scrypt. PBKDF2 was therefore about {slow_p} times slower, and scrypt about {slow_s} times slower. A person who logs in waits about one second. An attacker pays that price for every guess. If a password is chosen at random from <i>N</i> possibilities and one guess takes <i>t</i> seconds, the average search time is</p>
<div class="eq">T = (N / 2) · t <span class="n">(3)</span></div>
{table(5, 'Average time to find a random password on the test computer', ['Password', 'Bits', 'SHA-256', 'PBKDF2', 'scrypt'], T_st,
 f"Note: one guess at a time; medians of {TM['pbkdf2']['reps']} timing runs, {TM['date']}, Python {TM['python']}. “Random words” are drawn from a list of 7,776 words; “mixed” means 94 printable characters.")}
{fig(5, fig_storage(), 'Average search time by storage method (logarithmic scale)')}
<p>For a random eight-letter password, the method of storage alone changes the average search from {dur(ROWS[0]['sha256_years'])} to about {dur(ROWS[0]['pbkdf2_years'])}. The user does nothing differently. The table should still be read with care. The times describe one processor core running Python. Real attackers use many graphics cards, which can compute SHA-256 many thousands of times faster than this test. The <i>ratios</i> between the rows and columns are more useful than the absolute years.</p>
<p>Equation (3) also assumes a random password. People rarely choose at random. A password such as “password1” is among the first guesses in any attack, and no storage method can save it. This explains why the NIST guidelines require both parts: a slow, salted hash on the side of the system, and a check against known bad passwords on the side of the user.</p>

<h2>VI. Discussion and Conclusion</h2>
<h3>1. Two Kinds of Failure</h3>
<p>Placed side by side, the case and the experiments point in the same direction. The mathematical parts behaved as theory predicts: 50.0% of bits changed where 50% was expected, and collisions arrived close to the calculated time. The human and organizational parts in the case did not behave as planned at all. A contact list was wrong, and no one noticed. A certificate expired, and no one noticed for about ten months.</p>
<p>The difference is feedback. A broken calculation gives a visible error. A broken security control usually gives silence, and silence looks exactly like safety. The blind inspection tool at Equifax produced no alarms, which could easily be read as good news. The most useful lesson may therefore be a simple one: controls must be tested, and the absence of alarms must be questioned.</p>
<h3>2. Common Misunderstandings</h3>
<ul class="lst"><li><b>“Encrypted means safe.”</b> Encryption protects data in one place or on one path. It does not help when the attacker has valid credentials.</li>
<li><b>“Hashing is a type of encryption.”</b> A hash has no key and cannot be reversed. Passwords should be hashed, not encrypted.</li>
<li><b>“A fast hash is a better hash.”</b> Speed is good for checking files and bad for storing passwords.</li>
<li><b>“The padlock proves that a website is honest.”</b> It shows that the connection is encrypted and that the address matches a certificate. A dishonest site can have one too.</li>
<li><b>“We have the tool, so we are covered.”</b> Equifax had the inspection tool.</li></ul>
<h3>3. Practical Recommendations</h3>
<p>For organizations, the case suggests five habits: keep an up-to-date list of software and responsible people; confirm that urgent patches were installed instead of assuming it; record the expiry date of every certificate and set reminders; separate databases and give each account the least privilege it needs; and test regularly whether the alarms still work. Newer approaches such as zero trust architecture extend the fourth habit by checking every request, even from inside the network (Rose et al., 2020).</p>
<p>For students and other individuals, three habits bring most of the benefit: use a password manager to create long, random, different passwords; turn on multi-factor authentication for important accounts, especially e-mail; and install updates soon after they appear. The two days between the public warning and the first scan in the case show why “soon” matters.</p>
<h3>4. Limitations and Future Study</h3>
<p>This paper has several limitations. It studies one breach in one country, chosen because it is unusually well documented, and it relies on the official account. The mapping in Table 2 involves judgment, and another author might place some findings under a different function. The avalanche experiment tests a statistical property and says nothing about advanced attacks. The collision experiment uses shortened digests. The timing experiment uses one computer and one programming language. Future work could compare several breaches with the same framework, repeat the timing on graphics hardware, or include Argon2id, the function that OWASP currently lists first. A further topic is post-quantum cryptography, which prepares public-key systems for possible attacks by quantum computers.</p>
<h3>5. Conclusion</h3>
<p>This paper asked why real systems fail and what cryptography can guarantee. The experiments show that well-designed tools keep precise promises. One changed bit alters half of a digest, collisions cost what the birthday bound predicts, and slow hashing makes each guess hundreds of thousands of times more expensive. The Equifax case shows what those promises do not include. No algorithm updates a contact list, renews a certificate, or asks whether an order was carried out.</p>
<p>Digital trust is built by mathematics, broken by neglect, and repaired by people who are willing to check. Strong cryptography is necessary, but it is not sufficient. The remaining part is daily, patient, and often invisible work, and everyone who uses information systems has a small share in it.</p>

<h2>Acknowledgements</h2>
<p>The author thanks the course instructor and classmates for their guidance and support, and the public institutions whose open reports and standards made this analysis possible.</p>
<h2>References</h2>
<ol class="refs">{''.join(f'<li>{r}</li>' for r in REFS)}</ol>
</div></body></html>"""
open(os.path.join(HERE, 'paper.html'), 'w', encoding='utf-8').write(html)
import re
body = re.sub(r'<svg.*?</svg>|<style.*?</style>|<[^>]+>', ' ', html, flags=re.S)
print('paper.html written;', len(body.split()), 'words;', len(REFS), 'references; abstract', len(ABSTRACT.split()), 'words')
