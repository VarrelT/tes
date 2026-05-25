## Git for Beginners

### 1) Install Git

**macOS**

* Homebrew:

  ```bash
  brew install git
  ```

**Linux (Ubuntu/Debian)**

```bash
sudo apt update
sudo apt install -y git
```

**Linux (Fedora)**

```bash
sudo dnf install -y git
```

**Windows**

* Install “Git for Windows” (comes with **Git Bash**) from the official site.
* After install, open **Git Bash**.

### 2) Check installation

```bash
git --version
```

### 3) First-time setup (recommended)

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git config --global init.defaultBranch main
```

Check:

```bash
git config --global --list
```

---

## 2) Basic Git usage (clone → branch → checkout → push)

### A. Clone a repo

**Setup ssh keys**

On your terminal, run this command to setup a ssh-key. Ssh is a secure + convenient + professional way to access GitHub or servers.

```bash

ssh-keygen -t rsa -b 4096 -C "invited-github-email"
# keep enter for each of the questions

# copy manually the ssh-key value inside id_rsa.pub file, open with this command
cat /Users/apple/.ssh/id_rsa.pub
```

Then follow instructions [here](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/adding-a-new-ssh-key-to-your-github-account) 

**Clone a repo**

```bash
git clone git@github.com:oktavianidewi/uc-bd-material.git
cd uc-bd-material/module-1/week-1/

```

### B. Create a new branch

```bash
git switch -c week-1/your-name

# equivalent to

git checkout -b week-1/your-name
```

On your branch `week-1/your-name`, move to directory `module-1/week-1/sandbox`. 

```bash
cd sandbox
```

Create a new file called `hello.txt` with your name in it.

On terminal, run this command: `echo "Hello, my name is [Your Name]" > hello.txt`

### C. Check what changed

```bash
git status
```
Make sure you are in your branch: `week-1/your-name`

```bash
git diff
```

### D. Stage and commit

```bash
git add .
git commit -m "Describe what you changed"
```

### E. Push your branch to remote

```bash
git push -u origin week-1/your-name
```

After the first push, next time you can do:

```bash
git push
```

### F. Switch branches (checkout)

Modern:

```bash
git switch main
git switch week-1/your-name
```

Older:

```bash
git checkout main
git checkout week-1/your-name
```
