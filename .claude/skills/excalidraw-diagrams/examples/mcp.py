import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from lib import *
text(0, 8, "Host application", 14)
text(520, 8, "MCP servers", 14)
text(840, 8, "Real systems", 14)
rect(0, 40, 330, 290, stroke=GREY)
text(16, 52, "Chat assistant, IDE or custom agent", 13, MUTED)
rect(16, 85, 130, 225, fill=F_VIOLET, label="LLM +\nagent loop")
rows = [("Warehouse", "stdio (local process)", "Warehouse"),
        ("Catalog", "Streamable HTTP", "Data catalog"),
        ("Orchestrator", "Streamable HTTP + OAuth", "Orchestrator")]
for i, (srv, tr, sysname) in enumerate(rows):
    y = 85 + i * 90; cy = y + 25
    line([(146, cy), (176, cy)], MUTED, 2)
    rect(176, y, 138, 50, fill=F_GREY, label="MCP client")
    arrow([(322, cy), (512, cy)])
    text(417, cy - 22, tr, 13, BLUE, "middle")
    rect(520, y, 200, 50, fill=F_BLUE, label=f"{srv} MCP server")
    arrow([(728, cy), (832, cy)])
    rect(840, y, 150, 50, fill=F_GREY, label=sysname)
text(176, 345, "One client per server, one connection each.", 13, MUTED)
text(176, 362, "Messages are JSON-RPC.", 13, MUTED)
text(520, 345, "Each server talks to its system with its own", 13, MUTED)
text(520, 362, "credentials, or as the user when it uses OAuth.", 13, MUTED)
save(sys.argv[1], 1030, 420, "MCP architecture: the host application runs the LLM and the agent loop, with one MCP client per server. Each client connects to an MCP server over stdio (a local process) or Streamable HTTP, optionally with OAuth, using JSON-RPC messages. Each server talks to a real system, such as the warehouse, the data catalog or the orchestrator.")
