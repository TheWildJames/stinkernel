# Build a Kernel in Your Fork

This guide shows how to fork the repository, build one specific GKI kernel with GitHub Actions, and download the result. You do not need a local Linux build environment for the normal workflow.

> [!CAUTION]
> A successful build does not guarantee that a kernel will boot on a particular device. Confirm the device's GKI/KMI family, keep the stock `boot.img`, and have a tested recovery method before flashing. See the [Installation Guide](installation.md) before using an artifact.

## 1. Fork the Repository

1. Open [WildKernels/GKI_KernelSU_SUSFS](https://github.com/WildKernels/GKI_KernelSU_SUSFS).
2. Select **Fork**, choose your account, and create the fork.
3. Open the **Actions** tab in your fork.
4. If GitHub says workflows are disabled, select **I understand my workflows, go ahead and enable them**.

Normal kernel builds use the repository's built-in `GITHUB_TOKEN`. You do not need to create a personal access token or repository secret.

If a build reports that the token cannot create releases or update Actions data, open **Settings → Actions → General → Workflow permissions** in your fork and allow **Read and write permissions**. Organization policy can prevent a repository from granting those permissions.

> [!NOTE]
> Forking this repository copies the build orchestration. Kernel sources, root implementations, SUSFS, patches, AnyKernel3, managers, and other components are still fetched from their configured upstream repositories.

## 2. Kernel Version

This tree is pinned to **`6.1.176-android14-2026-09`** (`android14-6.1`, patch row `2026-09`). The kernel version and patch date are hardcoded in the workflow; there are no Kernel Version or OS patch level inputs.

You can confirm the device kernel with:

```bash
adb shell uname -r
```

## 3. Run One Build in the GitHub UI

1. Open **Actions** in your fork.
2. Select **Build Kernels**.
3. Select **Run workflow**.
4. Choose the branch containing your desired changes, normally `main`.
5. Set a **Root Flavor**.
6. Select **Run workflow**.

Recommended settings for a first build:

| Input | Recommended value | Reason |
| --- | --- | --- |
| Release Type | `CI` | Runs the build without creating a numbered `rN` release; artifacts stay on the Actions run. |
| Root Flavor | One implementation | Produces one kernel instead of KernelSU-Next, KernelSU, and BakaSU builds. `SukiSU-Ultra`, `FinaSU`, and `No Root` are opt-in only and are not part of `All`. |
| Feature toggles | Keep the defaults initially | Establishes a known baseline before customizing features. |

Root Flavor choices are `KernelSU-Next`, `KernelSU`, `BakaSU`, `SukiSU-Ultra`, `FinaSU`, `No Root`, or `All`. `All` builds KernelSU-Next, KernelSU, and BakaSU. `No Root` produces a kernel with no root implementation (and no manager APK). Install the matching manager after flashing a rooted build; see [Post-install Setup](post-install.md). Kernel version, patch date, branding, page size, and verified commit pins are fixed to `6.1.176-android14` in the workflow.

### Example: Android 14 / Linux 6.1.176

Use:

| Input | Value |
| --- | --- |
| Root Flavor | `KernelSU` |

The expected artifact prefix is:

```text
6.1.176-android14-2026-09-KernelSU
```

## 4. Run the Same Build with GitHub CLI

Install and authenticate [GitHub CLI](https://cli.github.com/), then replace `YOUR_USERNAME` with the owner of the fork.

```bash
gh workflow run main.yml \
  -R YOUR_USERNAME/GKI_KernelSU_SUSFS \
  --ref main \
  -f release_type=CI \
  -f root_flavor=KernelSU
```

Find and watch the run:

```bash
gh run list \
  -R YOUR_USERNAME/GKI_KernelSU_SUSFS \
  --workflow main.yml \
  --limit 10

gh run watch \
  -R YOUR_USERNAME/GKI_KernelSU_SUSFS \
  RUN_ID \
  --exit-status
```

## 5. Understand Source Modes and Side Effects

### Commit mode

The workflow always uses verified commits for components that are pinned. It is not a complete lockfile: KernelSU-Next and some patch/helper repositories still follow moving upstream tips. Keep the workflow run URL and the matching `BuildInfo` artifact for provenance.

### Release type

- `CI` builds Actions artifacts and leaves them on the run without creating a release. Use this mode for test builds.
- `Pre-Release` creates the next numbered `rN` prerelease and uploads release assets.
- `Release` creates the next numbered `rN` stable release and uploads release assets.

### Build cache

This project stores compiler caches in specially named GitHub Releases rather than using `actions/cache`. A missing cache on the first run is normal. The separate **Clear Cache** workflow permanently deletes those cache releases after its confirmation input is supplied.

## 6. Download the Result

From the web UI:

1. Open the completed workflow run.
2. Scroll to **Artifacts**.
3. Download the artifact ending in `-AnyKernel3` for the selected root flavor.
4. Download the matching `-BuildInfo` artifact and keep it with the kernel.
5. Download the manager APK for the same root flavor and any required module artifacts.

Common artifacts include:

- `*-AnyKernel3` — kernel package contents.
- `*-BuildInfo` — source and artifact provenance, including checksums.
- Manager APK artifacts — install the manager matching the selected root flavor.

To download with GitHub CLI:

```bash
gh run download \
  -R YOUR_USERNAME/GKI_KernelSU_SUSFS \
  RUN_ID \
  -p '*-AnyKernel3' \
  -p '*-BuildInfo' \
  -p '*.apk' \
  -D ./artifacts
```

`gh run download` extracts each artifact into a directory. Before flashing, create the AnyKernel3 ZIP with `anykernel.sh` and the other package files at the archive root—not inside an extra parent directory.

Follow the [Installation Guide](installation.md), then complete the [Post-install Setup](post-install.md). Kernel Flasher requires existing root; for an unrooted first installation, see the [manual `magiskboot` method](magiskboot.md).

## 7. Customize Safely

For input-only changes choose **Release Type**, **Root Flavor**, and any **Feature toggles** when dispatching. Branding, page size, kernel version, and commit pins are fixed to `6.1.176-android14` in the workflow.
For source or workflow changes, keep your fork's `main` branch synchronized and work on a separate branch:

```bash
git clone https://github.com/YOUR_USERNAME/GKI_KernelSU_SUSFS.git
cd GKI_KernelSU_SUSFS
git remote add upstream https://github.com/WildKernels/GKI_KernelSU_SUSFS.git
git switch -c my-kernel
# Make and commit your changes, then:
git push -u origin my-kernel
```

Run the workflow with `my-kernel` selected in the web UI or change `--ref main` to `--ref my-kernel` in the CLI examples.

To update an unchanged fork `main` later:

```bash
git fetch upstream
git switch main
git merge --ff-only upstream/main
git push origin main
```

If your fork's `main` contains custom commits, `--ff-only` will stop instead of rewriting them. Merge or rebase those changes deliberately; do not force-push without understanding what will be replaced.

## Troubleshooting

### The Run workflow button is missing

Enable workflows from the fork's **Actions** tab and confirm `main.yml` exists on the fork's default branch. You also need write access to the fork.

### The workflow creates more jobs than expected

Cancel the run and pick one **Root Flavor** rather than `All`.

### Release or cache steps fail with a permission error

Check **Settings → Actions → General → Workflow permissions** and the organization policy applied to the fork. Normal builds do not require a custom token.

### The kernel builds but does not boot

Do not retry by changing random feature switches. Restore the stock boot image, verify the exact kernel/KMI family, and collect the information requested by the project's issue templates. Generic GKI compatibility is broad, not universal.
