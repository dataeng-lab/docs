import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from lib import *
RW, RH, G = 190, 32, 8
def rows(x, y, items):
    for i, it in enumerate(items):
        yy = y + i * (RH + G)
        if it is None:
            rect(x, yy, RW, RH, stroke="#adb5bd", dash=True, label="dropped", fs=13, color="#adb5bd")
        else:
            doc, tenant = it
            ok = tenant == "acme"
            rect(x, yy, RW, RH, fill=F_GREEN if ok else F_GREY, label=f"{doc}  ·  tenant: {tenant}", fs=13)
top5 = [("doc 17", "globex"), ("doc 03", "acme"), ("doc 41", "initech"), ("doc 22", "globex"), ("doc 08", "initech")]
Y = 70
# post-filtering
text(0, 8, "Post-filtering: search first, then drop what fails the filter", 14, INK, bold=True)
text(0, 40, "1. Top 5 by similarity", 13, GREY)
rows(0, Y, top5)
arrow([(RW + 10, Y + 100), (RW + 60, Y + 100)])
text(RW + 70, 40, "2. Keep tenant = acme", 13, GREY)
rows(RW + 70, Y, [None, ("doc 03", "acme"), None, None, None])
text(0, Y + 5 * (RH + G) + 8, "Asked for 5 results, got 1", 14, RED, bold=True)
# pre-filtering
X = 520
text(X, 8, "Pre-filtering: the filter applies during the search", 14, INK, bold=True)
text(X, 40, "Top 5 by similarity among tenant = acme", 13, GREY)
rows(X, Y, [("doc 03", "acme"), ("doc 12", "acme"), ("doc 29", "acme"), ("doc 31", "acme"), ("doc 50", "acme")])
text(X + RW + 20, Y + 60, "Vectors from other\ntenants are skipped\nwhile walking the\nindex, so they never\ntake a result slot.", 13, MUTED)
text(X, Y + 5 * (RH + G) + 8, "Asked for 5 results, got 5, all matching", 14, GREEN, bold=True)
save(sys.argv[1], X + 450 + 20, Y + 5 * (RH + G) + 8 + 18 + 46, "Post-filtering: the vector search returns the top 5 documents, then drops those not in tenant acme, leaving 1 result out of 5. Pre-filtering: the search only considers acme documents, so it returns 5 results that all match.")
