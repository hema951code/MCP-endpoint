"""
Build a Live MCP Server -- exposes exactly one tool, `solve_challenge`,
over the Streamable HTTP transport.

On every tools/call for solve_challenge, the tool reads the challenge from
the HTTP request headers (NOT from the JSON tool-call body):

  X-Exam-Challenge : 32 lowercase hex chars, fresh per call.

It returns a single MCP text content block whose text is the first 16
lowercase hex characters of SHA-256("{challenge}:{normalizedEmail}"),
where normalizedEmail is the registered exam email, trimmed and lowercased.

Signature verification (X-Exam-Signature / X-Exam-Timestamp) is explicitly
optional and unscored per the task, so it is not implemented here.
"""
import hashlib
import os

from mcp.server.fastmcp import Context, FastMCP

EXAM_EMAIL = "22f1000951@ds.study.iitm.ac.in".strip().lower()

PORT = int(os.environ.get("PORT", 8080))

mcp = FastMCP(
    "exam-mcp-server",
    host="0.0.0.0",
    port=PORT,
    json_response=True,
)


@mcp.tool(structured_output=False)
async def solve_challenge(ctx: Context) -> str:
    """Solve the per-call exam challenge from the X-Exam-Challenge HTTP header."""
    request = ctx.request_context.request
    if request is None:
        raise ValueError("No HTTP request available in this transport context.")

    challenge = request.headers.get("x-exam-challenge")
    if not challenge:
        raise ValueError("Missing required X-Exam-Challenge header.")

    digest = hashlib.sha256(f"{challenge}:{EXAM_EMAIL}".encode("utf-8")).hexdigest()
    return digest[:16]


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
