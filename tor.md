# Secure Git & GitHub Operation Guide (Non-Tails OS)

Anonymity in version control requires isolating local environment metadata and decoupling your network routing signatures from your real-world identity.

---

## 1. Directory of Source Code Platforms

### Clear Web Git & GitHub Alternatives
1. **GitLab** (`gitlab.com`) – The largest enterprise-grade DevOps platform competing with GitHub.
2. **Bitbucket** (`bitbucket.org`) – Atlassian's forge, optimizing code tracking with Jira workflow integration.
3. **Codeberg** (`codeberg.org`) – A privacy-focused, non-profit Git forge hosted in Germany running Forgejo.
4. **SourceForge** (`sourceforge.net`) – One of the oldest central distribution networks for open-source binaries.
5. **Launchpad** (`launchpad.net`) – Canonical’s build platform, primarily hosting Ubuntu software repositories.
6. **Sourcehut** (`sourcehut.org`) – A hyper-minimal, high-performance forge that operates entirely without Javascript.
7. **Gitee** (`gitee.com`) – A major developer portal based in China, catering heavily to regional ecosystems.
8. **Radicle** (`radicle.xyz`) – A decentralized, peer-to-peer code collaboration network operating on public keys.
9. **Gitopia** (`gitopia.com`) – A decentralized, web3-native Git network governed by blockchain state files.
10. **NotABug** (`notabug.org`) – A public web platform dedicated strictly to hosting non-proprietary, free software.
11. **Disroot Code** (`code.disroot.org`) – A public instance hosted by a privacy-oriented collective utilizing Forgejo.
12. **AWS CodeCommit** (`://amazon.com`) – Secure, managed cloud hosting modules within Amazon Web Services.
13. **Azure DevOps** (`://microsoft.com`) – Enterprise service framework heavily integrated into Windows ecosystems.
14. **Google Cloud Source Repositories** (`://google.com`) – Fully private repository tracks running on GCP.
15. **Coding.net** (`coding.net`) – A multi-tenant software pipeline and repository service running in East Asia.
16. **Assembla** (`assembla.com`) – Secure enterprise code management running multi-tenant SVN, Git, and Perforce.
17. **Beanstalk** (`beanstalkapp.com`) – Streamlined cloud management platform focusing on instantaneous deployment.
18. **ChiselApp** (`chiselapp.com`) – Specialized system built specifically to host Fossil-based source structures.
19. **Planio** (`planio.com`) – Managed application integrating Redmine workflow frameworks with Git storage trackers.
20. **ProjectLocker** (`projectlocker.com`) – Minimalist hosting solution providing automated SVN and Git workspace paths.

### Tor-Accessible / Self-Hostable Git Platforms
*Note: Any self-hostable open-source engine can be bound directly to a local loopback interface and safely run as a Tor Hidden Service (`.onion`).*

1. **Forgejo** – The standard community fork of Gitea designed to prioritize strict user independence.
2. **Gitea** – A lightweight, highly optimized engine written in Go, requiring very low server resource footprints.
3. **Gogs** – The hyper-minimalist software core that Gitea originally split from; ideal for embedded nodes.
4. **GitLab CE** – The self-hostable Community Edition version of GitLab packed with localized runner pipelines.
5. **OneDev** – A lightweight, comprehensive DevOps platform with deep structural search mechanics.
6. **GitBucket** – A Java/Scala software implementation specifically designed to look and feel identical to GitHub.
7. **Kallithea** – A Python-centric engine capable of managing both Git and Mercurial repository states.
8. **Rhodecode** – Comprehensive on-premise application governing Git, Subversion, and Mercurial pipelines together.
9. **Phorge** – The modernized, community-driven fork of the minimalist Phabricator engineering environment.
10. **Cgit** – A lightning-fast raw repository visualizer written in C, built for raw terminal performance.
11. **Gitweb** – The default, traditional multi-page web directory viewer bundled into core Git packages.
12. **Fossil** – A completely self-contained version control framework packing a built-in wiki and bug tracker.
13. **Apache Allura** – An extensible, modular development environment housing wiki assets, ticketing, and Git data.
14. **Pagure** – The Python-powered Git software forge built and maintained by the Fedora Project engineering teams.
15. **GitPrep** – A clean GitHub visual clone engineered entirely using the Perl programming language.
16. **GitList** – A streamlined interface constructed on PHP, enabling direct browsing of local raw Git directories.
17. **SoftServe** – A highly unique Git environment that renders repositories purely as an interactive SSH terminal TUI.
18. **Klaus** – A minimalist, responsive browser for raw local repository structures written using Python.
19. **Gitolite** – A low-level authentication layer managing complex multi-user repository rules via simple SSH keys.
20. **Git Daemon** – The raw Git protocol engine (`git daemon --export-all`), easily tunneled through any proxy.

---

## 2. Identity & Network Isolation
* **Whonix / Qubes OS Architecture**: Run a dual-virtual machine setup (Whonix-Gateway + Whonix-Workstation). This forces all operating system traffic through Tor at the hypervisor level, preventing accidental DNS or WebRTC leaks.
* **Tor Browser for Registry**: Register and access the web interface exclusively using the Tor Browser on its highest security configuration.
* **Burner Registrations**: Register using an anonymous email provider (e.g., ProtonMail via their `.onion` address) that requires no mobile SMS verification.
* **Enforce App-Based 2FA**: Immediately configure TOTP authentication (e.g., Aegis, Authenticator) to completely bypass SMS verification challenges.

---

## 3. Local Git Metadata Sanitization
Git records machine configuration markers inside every commit object. You must overwrite these tracking values globally or within your local repository workspace (`.git/config`).

```bash
# Overwrite identifying names and email markers
git config --global user.name "Anonymous_Dev"
git config --global user.email "developer@onionmail.org"

# Force timestamps to a generic uniform value to break temporal profiling
export GIT_AUTHOR_DATE="2026-01-01T00:00:00Z"
export GIT_COMMITTER_DATE="2026-01-01T00:00:00Z"

# Turn off automatic GPG signing unless using an isolated anonymous key
git config --global commit.gpgsign false
```

---

## 4. Tor-Routed Git Transport Layer
To prevent your real IP address from hitting the code forge during a `git push` or `git pull` sequence, route CLI commands through your local Tor proxy.

### Method A: Global HTTP Proxy Integration
```bash
# Map local Git traffic through the standard Tor SOCKS5 proxy port
git config --global http.proxy socks5h://127.0.0.1:9050
```

### Method B: Tor Hidden Service SSH Routing
If connecting to an independent `.onion` Gitea instance over SSH, modify your local SSH client routing profile (`~/.ssh/config`):

```text
Host *.onion
    ProxyCommand nc -X 5 -x 127.0.0.1:9050 %h %p
```

