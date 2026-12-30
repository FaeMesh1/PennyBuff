# Security and privacy

The core reads packaged data, processes text in memory and sends the result to its caller. It has no model endpoint, network listener, upload function or prompt history. MCP uses standard input and output. The tools accept structured values and offer no file selection or shell execution. Installation and release scripts write files when explicitly run.

The host agent controls the conversation, logging, tool traces and remote processing. A local helper cannot guarantee that a hosted conversation is private. Avoid sensitive client material unless the host is approved for it. Shell arguments may enter command history. Pass JSON through stdin when integrating a tool.

The input layer rejects common credential patterns, control characters, duplicate keys in CLI JSON and some model markup. It cannot identify every secret or hostile instruction. Treat briefs, examples and review notes as untrusted content. Keep them out of executable commands. Validate any further use of generated prompts in other systems.

Keep the review mapping private until all votes are submitted. A draft can reveal its own author through the wording or an embedded signature. Remove identifying material before creating a panel.

## Reporting

Use the hosting project's private reporting channel when available. Include the version, the affected command and a minimal reproduction using invented input. Leave out tokens, unpublished briefs and live configuration. If a private channel is unavailable, ask for one without posting sensitive details.
