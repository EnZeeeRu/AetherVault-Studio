/* AVS_TOOL_START
{
  "title": "Polyglot Node.js Starter (AOCC)",
  "codename": "NodeOwl",
  "tag": "nodeowl",
  "interpreter": "node",
  "version": "1.0.0",
  "author": "Any Owl",
  "icon": "🌐",
  "category": "polyglot",
  "trust_tier": "safe_auto",
  "description": "Zero-Python Node.js starter script! Copy & remove leading '_' to auto-load as @nodeowl / /nodeowl.",
  "parameters": {"query": "string"},
  "ai_instructions": "Pass a short greeting target in 'query'. Loaded on-demand via vault.toolbox.schema('poly_nodeowl') or @nodeowl.",
  "examples": ["vault.call_tool('poly_nodeowl', {'query': 'AetherVault'})"]
}
AVS_TOOL_END */

let raw = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', chunk => { raw += chunk; });
process.stdin.on('end', () => {
  let args = {};
  try { args = JSON.parse(raw || '{}'); } catch (e) {}
  const q = String(args.query || 'World').trim();
  console.log(JSON.stringify({
    ok: true,
    summary: `🌐 Node.js Polyglot Owl says hello to ${q}! (Node ${process.version})`
  }));
});
