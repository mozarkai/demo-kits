# Publishing and sharing the Mozark onboarding kit

For the Mozark owner of this repository. Partners and new users follow the guide (Part 3, Install the kit), not this file.

## How sharing works

A Claude plugin is shared through a **marketplace**: a Git repository that holds `.claude-plugin/marketplace.json`. This folder already is one. Users add the repository once, then install the plugin from it. There is no upload step and no review when you host your own marketplace. Claude Code reads the repository with **each user's own git access**, so:

| Repository visibility | Who can install | Use it when |
|---|---|---|
| **Public** (recommended) | Anyone with the repo name | Partners and new users outside Mozark. The kit contains no secrets |
| Private | Only people you add as collaborators, signed in to GitHub on their machine (`gh auth login`, then `gh auth setup-git`) | Internal pilots only |
| No repository | Whoever you send a zip to | One-off sharing: they use claude.ai or Desktop › Customize › Plugins › Upload plugin, and get no updates |

## 1. Create the repository (once)

1. On GitHub create `mozarkai/demo-kits` (or another name; see step 4). Make it **Public**. Do not add a README, because this folder has one.
2. In this folder:

   ```
   cd "Enterprize Demos/mozark-demo-kits"
   git init -b main
   git add .claude-plugin plugins README.md PUBLISHING.md .gitignore
   git status          # check: no explore/, source/, doc/, .venv, state.json or .idtoken
   git commit -m "Mozark onboarding kit 0.3.0"
   git remote add origin https://github.com/mozarkai/demo-kits.git
   git push -u origin main
   ```

   `.gitignore` keeps the dry-run tooling (`explore/`, which holds a browser session and a sign-in token), the sources and the HTML docs out of the repository. Always run `git status` before the first push.

## 2. Test the install as an outsider would

On a machine or account other than yours (or after `/plugin uninstall`):

```
/plugin marketplace add mozarkai/demo-kits
/plugin install mozark-onboarding@mozark-demo-kits
/mcp      # mozark › Authenticate › sign in with a fresh Free Mozark account
```

Then say "I'm new to Mozark, where do I start?" and run Part 2 and step 5.1 of the guide end to end.

## 3. Share with partners and new users

Send three links and a short message:

- The guide: https://claude.ai/artifact/W3GrAa1XurrF2D7pQx93G9 (Part 3 has the install steps for VS Code, Cursor, JetBrains, terminal and Desktop)
- The Edu Learning PRD: https://claude.ai/artifact/NiSaReqZ5bXBDnxTs7ufe7
- The Lumora scope: https://claude.ai/artifact/4yukkgs6ZzzHdPcpVt2tqL

The three pages are private until you share them. On each page use **Share** and choose the audience (people, your organisation, or anyone with the link) **before** you send them. The guide links to the other two, so share all three the same way.

Message template:

> Welcome to Mozark. Our onboarding kit lets Claude walk you through the platform on a real app.
> 1. Sign up at https://id.mozark.ai (free).
> 2. Follow Part 3 of the guide to add the kit to Claude Code in VS Code or your terminal: `/plugin marketplace add mozarkai/demo-kits`, then `/plugin install mozark-onboarding@mozark-demo-kits`.
> 3. Ask Claude: "I'm new to Mozark, where do I start?"
> Guide: <link>

## 4. If the repository name differs

Replace `mozarkai/demo-kits` in `README.md` and in the guide (`doc/index.html`, Part 3 and the message template), then republish the guide. The marketplace name (`mozark-demo-kits`) and plugin name (`mozark-onboarding`) stay the same.

## 5. Release an update

1. Change the files; update `reference/working-notes.md` if how a step is done changed. Keep platform defects out of this public repo; they belong in the internal findings page.
2. Bump `version` in `plugins/mozark-onboarding/.claude-plugin/plugin.json`. Users only receive an update when it changes.
3. `claude plugin validate --strict ./plugins/mozark-onboarding`
4. Commit and push.
5. Users run `/plugin marketplace update mozark-demo-kits`. Auto-update is off by default for third-party marketplaces; users can turn it on in `/plugin` › Marketplaces.

## Optional

- **Teams that share a code repository** can pre-register the marketplace for everyone by committing `.claude/settings.json` with:

  ```json
  {
    "extraKnownMarketplaces": {
      "mozark-demo-kits": { "source": { "source": "github", "repo": "mozarkai/demo-kits" } }
    },
    "enabledPlugins": { "mozark-onboarding@mozark-demo-kits": true }
  }
  ```

  Each teammate trusts the folder once, then runs `/plugin install mozark-onboarding@mozark-demo-kits`.
- **Anthropic's plugin directory** (one-click install from claude.ai): submit at https://claude.ai/directory/manage. It needs a paid plan, a public GitHub repository, and an automated scan plus human review per listing. Worth doing once the kit is stable. Note that the coding parts (step 5.6, the SAP code and the full STLC story) need Claude Code or Cowork; on claude.ai chat only the skills and the Mozark connector work.
- **Organisation-wide rollout** (Claude Team or Enterprise): an owner can add the marketplace in the claude.ai admin console and mark the plugin as installed by default for members.
