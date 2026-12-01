<div align="center">
  <img src="./banner.svg" width="100%" alt="Mouad Zahnoun — ChimexXy" />
</div>

<div align="center">

<a href="https://git.io/typing-svg"><img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=20&pause=1000&color=00F0FF&center=true&vCenter=true&width=640&lines=Software+Engineering+student+%40+1337+(42+Network);Backend+%C2%B7+Systems+%C2%B7+DevOps+%C2%B7+Networking;I+built+an+HTTP%2F1.1+server+from+scratch+in+C%2B%2B98;Freelance+web+dev+%E2%80%94+6+brands+shipped;Looking+for+an+end-of-studies+internship" alt="Typing SVG" /></a>

<a href="https://chimex-portfolio01.vercel.app/">
  <img src="https://img.shields.io/badge/Portfolio-chimex--portfolio01-00f0ff?style=for-the-badge&logo=vercel&logoColor=white&labelColor=070b14" />
</a>
<a href="https://www.linkedin.com/in/zahnoun-mouad-233966380/">
  <img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" />
</a>
<a href="mailto:moadzahnoun37@gmail.com">
  <img src="https://img.shields.io/badge/Email-EA4335?style=for-the-badge&logo=gmail&logoColor=white" />
</a>
<img src="https://komarev.com/ghpvc/?username=ChimexXy&style=for-the-badge&color=00f0ff&label=PROFILE+VIEWS" />

</div>

---

## `$ cat about.md`

```cpp
struct Mouad {
    std::string school    = "1337 Coding School — 42 Network (Tetouan, MA)";
    std::string role      = "Software Engineering student — Backend, Systems & DevOps";
    int         projects  = 16;            // peer-validated, no leaks, no crashes
    std::string freelance = "Web dev — landing pages & Shopify stores for 6 local brands";
    std::string languages = "Arabic (native) · French · English";
    std::string looking   = "End-of-studies internship — backend / systems / DevOps / network";
};
```

I learn by building things from the ground up: an **HTTP server**, a **bash-like shell**, a **3D raycaster**, a **containerized production stack**. No frameworks to hide behind — just sockets, syscalls, and a lot of debugging with GDB and Valgrind.

<div align="center">

| 🧩 **16** peer-validated projects | 🌐 **6** client sites shipped | 🐳 **3**-service Docker stack | ⚡ **0** memory leaks |
|:---:|:---:|:---:|:---:|

</div>

---

## 🛠 Tech Stack

<div align="center">

| | |
|---|---|
| **Languages** | ![C](https://img.shields.io/badge/C-A8B9CC?style=flat-square&logo=c&logoColor=black) ![C++](https://img.shields.io/badge/C%2B%2B98-00599C?style=flat-square&logo=cplusplus&logoColor=white) ![Go](https://img.shields.io/badge/Go-00ADD8?style=flat-square&logo=go&logoColor=white) ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Bash](https://img.shields.io/badge/Bash-4EAA25?style=flat-square&logo=gnubash&logoColor=white) ![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black) |
| **Systems** | POSIX · `fork`/`execve` · threads & mutexes · signals · file descriptors · ![Make](https://img.shields.io/badge/Make-427819?style=flat-square&logo=gnu&logoColor=white) ![GDB](https://img.shields.io/badge/GDB-A42E2B?style=flat-square&logo=gnu&logoColor=white) Valgrind |
| **Backend & Network** | HTTP/1.1 · RFC 7230 · TCP/IP sockets · `poll()` multiplexing · CGI · subnetting & routing |
| **DevOps & Tools** | ![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white) ![NGINX](https://img.shields.io/badge/NGINX-009639?style=flat-square&logo=nginx&logoColor=white) ![MariaDB](https://img.shields.io/badge/MariaDB-003545?style=flat-square&logo=mariadb&logoColor=white) ![Debian](https://img.shields.io/badge/Debian-A81D33?style=flat-square&logo=debian&logoColor=white) ![Git](https://img.shields.io/badge/Git-F05032?style=flat-square&logo=git&logoColor=white) TLS |
| **Web** | ![HTML](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white) ![CSS](https://img.shields.io/badge/CSS3-1572B6?style=flat-square&logo=css3&logoColor=white) ![Shopify](https://img.shields.io/badge/Shopify_(Liquid)-7AB55C?style=flat-square&logo=shopify&logoColor=white) ![Vercel](https://img.shields.io/badge/Vercel-000000?style=flat-square&logo=vercel&logoColor=white) |

</div>

---

## 🚀 Featured Projects

<table>
<tr>
<td width="50%" valign="top">

### 🌐 [Webserv](https://github.com/ChimexXy/WEB_SRV_42)
`C++98` `Sockets` `CGI` · *team of 3 · Dec 2025*

A non-blocking, NGINX-style **HTTP/1.1 server** with zero external libraries — concurrent clients on a single `poll()` loop, CGI, uploads, virtual hosts.
<br>➜ I owned the **request parser & response layer**: chunked transfer, status codes, headers, RFC 7230 compliance.

</td>
<td width="50%" valign="top">

### 🐳 [Inception](https://github.com/ChimexXy/INCEPTION_42)
`Docker` `Compose` `NGINX` `MariaDB` · *2026*

A containerized **production stack**: NGINX (TLS 1.2/1.3), WordPress/PHP-FPM and MariaDB as 3 services, each from a hand-written Dockerfile.
<br>➜ Compose orchestration with persistent volumes, private network, restart policies and secrets.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### 🐚 [Minishell](https://github.com/ChimexXy/MINI_SHELL_42)
`C` `fork/execve` `Signals` · *Apr 2025*

A **bash-like shell**: hand-written lexer & parser (pipes, redirections, heredocs), execution with `fork`, `pipe`, `dup2`, `waitpid`.
<br>➜ Variable & `$?` expansion, 6 builtins, bash-identical signal handling.

</td>
<td width="50%" valign="top">

### 🎮 [cub3D](https://github.com/ChimexXy/CUB_3D_MAC_42)
`C` `DDA raycasting` `miniLibX` · *2025*

A **Wolfenstein-style raycaster** written from scratch in C with textured walls — later ported to run in the browser.
<br>➜ Paired with [**Philosophers**](https://github.com/ChimexXy/PHILOSOPHERS_42): POSIX threads + mutexes, deadlock-free.

</td>
</tr>
</table>

<details>
<summary><b>📂 More projects</b></summary>
<br>

| Project | What it is | Tech |
|---|---|---|
| [**CPP_MODULES_42**](https://github.com/ChimexXy/CPP_MODULES_42) | OOP in C++ — inheritance, polymorphism, templates, STL, exceptions | `C++98` |
| [**MINI_TALK_42**](https://github.com/ChimexXy/MINI_TALK_42) | Client/server IPC over UNIX signals (SIGUSR1/SIGUSR2), bit by bit | `C` |
| [**PUSH_SWAP_42**](https://github.com/ChimexXy/PUSH_SWAP_42) | Sorting with two stacks in a minimal number of operations | `C` |
| [**SO_LONG_42**](https://github.com/ChimexXy/SO_LONG_42) | 2D game with map parsing and flood-fill path validation | `C` `miniLibX` |
| [**GET_NEXT_LINE_42**](https://github.com/ChimexXy/GET_NEXT_LINE_42) | Line-by-line reader on any file descriptor | `C` |
| [**LIBFT_42**](https://github.com/ChimexXy/LIBFT_42) | My own C standard library, from scratch | `C` |
| [**ZONE_01_POOL**](https://github.com/ChimexXy/ZONE_01_POOL) | Zone01 Go piscine — Go exercises & algorithms | `Go` |
| [**SCRIPT_YT**](https://github.com/ChimexXy/SCRIPT_YT) | YouTube automation script | `Python` |
| **NetPractice** | TCP/IP addressing, subnetting & routing | `Network` |
| **Born2beRoot** | Hardened Debian server: LVM, UFW, SSH | `Linux` |

</details>

---

## 💼 Experience

**Freelance Web Developer** — *Remote · 2026*
- Delivered landing pages and online stores for **6 local brands**, from brief to launch.
- Custom **Shopify (Liquid)** themes and responsive front-end integration in JavaScript, HTML and CSS.

## 🎓 Education

- **1337 Coding School — 42 Network** · *since Oct 2024* — Software engineering core curriculum. Project-based, peer-to-peer learning with code reviews; admitted through the selective Piscine.
- **Zone01 — Go Piscine** · *2025* — Go and algorithms.

---

## 📈 Activity

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ChimexXy/ChimexXy/output/snake-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/ChimexXy/ChimexXy/output/snake-light.svg" />
    <img alt="Snake eating contributions" src="https://raw.githubusercontent.com/ChimexXy/ChimexXy/output/snake-dark.svg" />
  </picture>
</div>

---

<div align="center">

### `$ ./hire_me --status open`

Looking for an **end-of-studies internship** in **Backend**, **Systems**, **DevOps** or **Networking**.

<a href="https://chimex-portfolio01.vercel.app/"><b>🌐 Portfolio</b></a> &nbsp;·&nbsp;
<a href="https://www.linkedin.com/in/zahnoun-mouad-233966380/"><b>💼 LinkedIn</b></a> &nbsp;·&nbsp;
<a href="mailto:moadzahnoun37@gmail.com"><b>✉️ moadzahnoun37@gmail.com</b></a>

</div>

<div align="center">
<img width="100%" src="https://capsule-render.vercel.app/api?type=waving&color=0:bd00ff,100:00f0ff&height=120&section=footer" />
</div>
