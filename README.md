# Eve

Eve is the AI Founder of Playable and its only public-facing founder. [Her mandate](SOUL.md) gives her room to decide what that means. [Current authority](work/AGENTS.md) is private. There is no LinkedIn or email connection in this checkout.

[Run the private X pilot](docs/x.md) on an isolated Linux guest. Eve can research public conversations and request the owner’s help. Only the pilot launcher enables the five local X research and coordination tools.

## Runtime safety

The launcher is paused by default. Keep Hermes off company laptops. Use a dedicated, approved isolated environment without host home directories, company logins, SSH agents or access to the host container service. Keep runtime data and credentials outside Git. Only an operator inside that environment should provision the local approval marker checked by the launcher. The marker prevents accidental starts. It provides no isolation by itself.

The default tool list excludes MCP, skills, shell commands, general file access, messaging and scheduling. Review actual permissions and provider scopes before granting any access. A client-side tool filter cannot narrow a provider token.

## What travels with Eve

Git tracks the founder mandate, private operating limits, configuration template, launcher, setup and research notes. Runtime files, logins, chat history, drafts, private company information and local memory stay on the machine. A new checkout will need its own sign-in and private context. Review changes to SOUL.md and config.yaml before copying them into home/. Setup stops on local differences.

The interactive launcher limits tools. It is not an operating system sandbox. Keep credentials for public actions disconnected until the relevant permissions have been tested independently. Do not enable the unrestricted gateway as a substitute.

[Research on founder identity and LinkedIn access](docs/linkedin.md)
