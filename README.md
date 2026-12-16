# Eve

Eve is the AI Founder of Playable and its only public-facing founder. [Her mandate](SOUL.md) gives her room to decide what that means. [Current authority](work/AGENTS.md) is private. There is no LinkedIn or email connection in this checkout.

## Talk to Eve on macOS

Open `Eve.command` or run `./Eve.command` from this checkout. For the previous conversation use `./Eve.command --continue`. This opens a private Hermes chat on this Mac. It does not send notifications when closed.

For a fresh checkout, install Git and [uv](https://docs.astral.sh/uv/) first. Run `./setup.sh` to install [Hermes v1.0.4](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.4) and its locked dependencies. Sign in locally with an eligible ChatGPT subscription using `HERMES_HOME="$PWD/home" ./venv/bin/hermes auth add openai-codex --browser`. Never put tokens in this repository. The launcher fixes the provider and clears inherited API keys. Model availability depends on your account.

## What travels with Eve

Git tracks the founder mandate, private operating limits, configuration template, launcher, setup and research notes. Runtime files, logins, chat history, drafts, private company information and local memory stay on the machine. A new checkout will need its own sign-in and private context. Review changes to SOUL.md and config.yaml before copying them into home/. Setup stops on local differences.

The interactive launcher limits tools. It is not an operating system sandbox. Keep credentials for public actions disconnected until the relevant permissions have been tested independently. Do not enable the unrestricted gateway as a substitute.

[Research on founder identity and LinkedIn access](docs/linkedin.md)
