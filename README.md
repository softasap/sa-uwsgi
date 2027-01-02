sa-uwsgi
========

[![CI](https://github.com/softasap/sa-uwsgi/actions/workflows/ci.yml/badge.svg)](https://github.com/softasap/sa-uwsgi/actions/workflows/ci.yml)

uwsgi in emperor mode.

Init systems supported: **systemd** (Ubuntu/Debian/EL) and **OpenRC**
(Alpine).

Install model: the pinned upstream uWSGI sdist is compiled at install time
into a dedicated virtualenv (`uwsgi_venv`, default `/opt/uwsgi`) under the
DISTRO python3 — the binary then lands at `/opt/uwsgi/bin/uwsgi`. The
emperor watches `/etc/uwsgi/vassals/`: drop an `.ini` file there and it is
picked up within seconds (`emperor-tyrant` mode: the vassal runs with the
uid/gid owning the vassal file).

Platform / version map (verified live 2026-12-31)
--------------------------------------------------

| platform            | python (build+run)         | uWSGI                          |
|---------------------|----------------------------|--------------------------------|
| ubuntu 24.04        | distro `python3` (3.12)    | pip-pinned 2.0.31 (upstream)   |
| debian 13 (trixie)  | distro `python3` (3.13)    | pip-pinned 2.0.31 (upstream)   |
| rocky 9             | appstream `python3.11`     | pip-pinned 2.0.31 (upstream)   |
| alpine 3.19 (box)   | distro `python3`           | pip-pinned 2.0.31 (upstream)   |

Upstream uWSGI ships sdist only (no wheels), so the role provisions the
distro python toolchain (interpreter + headers + compiler) and compiles
2.0.31 once at install time. EL uses `python3.11` explicitly: rocky 9's
unversioned `python3` is 3.6 (EOL), while appstream ships a modern
`python3.11`. uWSGI 2.0.x is actively maintained (2.0.29 2025-04,
2.0.30 2025-06, 2.0.31 2025-10). Distro `uwsgi` packages exist across
the matrix but at a wide, distro-frozen spread; keeping the legacy
pip-native install path (tracked, pinned, version-asserted) preserves
the role-owned emperor/service wiring unchanged.

Example of usage (all parameters are optional)

Simple

```YAML
  roles:
    - {
        role: "sa-uwsgi",
      }
```

Advanced:

```YAML
  roles:
    - {
        role: "sa-uwsgi",
        option_install_python3: true,   # distro python3 toolchain (default true)
        uwsgi_version: "2.0.31",        # pinned upstream sdist
        uwsgi_venv: "/opt/uwsgi"        # virtualenv owning the uwsgi binary
      }
```

Serving an app (vassal)
-----------------------

The role ships the emperor and the layout; your application joins by
dropping a vassal file into `/etc/uwsgi/vassals/`:

```ini
# /etc/uwsgi/vassals/myapp.ini
[uwsgi]
chdir = /srv/myapp
wsgi-file = myapp/wsgi.py
socket = 127.0.0.1:3031
master = true
processes = 4
```

With `emperor-tyrant = true` the vassal runs as the uid/gid owning
`myapp.ini` — chown it to the app user to drop privileges. Note tyrant
mode REFUSES root-owned vassal files (they would defeat the privilege
drop), so the file must carry the app user's ownership, e.g.
`chown app:app /etc/uwsgi/vassals/myapp.ini` with mode `0640`. Reference
the uwsgi socket from nginx/apache as usual (proxy or `uwsgi_pass`).

Legacy `uwsgi_pip` variable (pip vs pip3 executable choice) no longer has
an effect: the install always uses the venv's own pip.

Documented drops (2026-12-31 boilerplate migration)
---------------------------------------------------

- **python2 toolchain path** (`tasks_python.yml`: python-pip, python-dev,
  virtualenv/virtualenvwrapper, alpine glibc bootstrap, EPEL wiring) —
  removed; python2 is EOL. `option_install_python` remains as a
  backward-compatible no-op.
- **source-built python** (`tasks_python3.yml` used to download pinned
  `Python-3.6.4.tgz` from python.org and `./configure && make install`)
  — replaced by the distro python3 toolchain (3.6 is EOL; the source
  build duplicated sa-python3's job). `python_version` variable is gone.
- **upstart and supervisord init flavors** (`uwsgi_upstart.conf.j2`,
  `uwsgi_supervisord.conf.j2`) — removed; supported init systems are now
  systemd + OpenRC (the legacy `upstart_system` fact is still set for
  downstream compatibility). The legacy file also contained a duplicated
  systemd "start service" task — now a single task.
- **Alpine glibc shim** (sgerrand alpine-pkg-glibc downloads) — removed;
  modern alpine runs native musl python3 and compiles uwsgi against it.

see box-example for deployment demo

## Migration notes

### From 1.4.0

- `option_install_python` — still accepted but has no effect. It gated the Python 2 toolchain (EOL); use `option_install_python3` instead.

Copyright and license
---------------------

Code is dual licensed under the [BSD 3 clause] (https://opensource.org/licenses/BSD-3-Clause) and the [MIT License] (http://opensource.org/licenses/MIT). Choose the one that suits you best.

Reach us:

Subscribe for roles updates at [FB] (https://www.facebook.com/SoftAsap/)

Join gitter discussion channel at [Gitter](https://gitter.im/softasap)

Discover other roles at  http://www.softasap.com/roles/registry_generated.html

visit our blog at http://www.softasap.com/blog/archive.html
