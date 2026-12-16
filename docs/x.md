# Eve on X

The pilot allows public research and private drafts. The owner can introduce Eve or respond manually. Eve has no publishing, reply, DM or account-management tools. Reading a mention never grants write access.

## First boot

Use one private Linux guest with a persistent home directory, a non-root user, Git, Python 3.9+, flock and uv on PATH. Keep the desktop private. Avoid shared images, company mounts, forwarded credentials, public ports and personal browser sessions. The approval file is an operator acknowledgement. Isolation comes from the guest.

Run these commands only inside that guest after reviewing the checkout.

```sh
git clone --single-branch --branch eve/x-pilot https://github.com/asuhag1987/eve.git
cd eve
python3 -m unittest -v test_x_pilot
mkdir -m 700 home
touch home/isolated-runtime-approved
./x-pilot init
./x-pilot prepare
./x-pilot status
```

Prepare verifies the Hermes revision, installs dependencies and tests the local MCP server. Expect search_recent, public_profile, mentions, budget and ask_owner. Stop on extra tools, an unexpected model or a paid provider prompt. Confirm the restricted chat tool list before connecting X. Use `./x-pilot login` for the dedicated OpenAI session via device authorization and `./x-pilot chat` for private conversation. Verify access against the existing subscription.

## Connect and supervise

Use a dedicated X developer app with app-only public read access. Check [rates and billing](https://docs.x.com/x-api/getting-started/pricing) first. Require a provider spending limit of at most $25, no more than $25 credit, automatic recharge off and no other consumers. Stop if those controls or the assumed prices are unavailable. Record the starting usage in the console.

Enter Eve's @handle and the app-only bearer at the hidden token prompt of `./x-pilot connect` inside the guest. Keep secrets out of chat, command lines, Git and recordings. Run `./x-pilot work` once, then `./x-pilot inbox`. Review the actual tool calls and compare the console delta with reservations before further sessions. Use `./x-pilot pause` to block new reads and work runs, Ctrl-C to interrupt an active turn, and `./x-pilot resume` to restore reads. In-flight requests may finish.

Each request reserves five cents before sending, including failed requests. At $0.005 per post for up to ten posts or $0.01 per user, this covers each call at the checked prices. First mention lookup can use two calls. Reservations stop at $2 per India calendar day and $20 for the experiment. The remaining $5 is a buffer. Local reservations are estimates. Reconcile with actual charges. Never clone, restore an older snapshot or reinitialize a funded pilot. On loss of state, revoke the token and reconcile first.

The inbox shows the latest 25 private requests. Estimates share 25 minutes per India calendar day. Check it on the guest. There is no push delivery. Hermes history may include raw X results. Keep the guest private, avoid confidential search terms and limit retention. Revoke both grants and remove guest data at retirement.

## Optional background operation

Only after a successful supervised turn on an always-on Linux guest with a persistent systemd user manager, the operator can schedule the same bounded command. This example runs every six hours and expires on reboot. It sends no terminal output to the journal.

```sh
systemd-run --user --unit=eve-research --on-active=6h --on-unit-inactive=6h \
  -p RuntimeMaxSec=20min -p StandardOutput=null -p StandardError=null "$PWD/x-pilot" work
```

Stop with `systemctl --user stop eve-research.timer eve-research.service`. No timer is installed by setup. A paused free guest cannot run it reliably.

Before any public automation, verify the visible human-run manager link and disclosure, [developer guidelines](https://docs.x.com/developer-guidelines), [automation rules](https://help.x.com/en/rules-and-policies/x-automation), applicable approval, opt-outs and [reply eligibility](https://docs.x.com/x-api/posts/manage-tweets/integrate). Public authority requires a separate decision.
