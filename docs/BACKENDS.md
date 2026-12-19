# Backend setup: Mac and PC

Both machines only need **LM Studio** and a model. No Python, no git, nothing else.
When you are done, each machine answers on `http://<its-address>:1234/v1/models`
and the Pi's `/health` shows `up`.

Order: **PC first**, then the Mac. Until the Mac is done, `/health` shows the Mac
as `down`. That is expected.

The download on lmstudio.ai is now called **LM Studio Bionic**. On Windows pick
**Windows x64** (ARM64 is only for Snapdragon laptops). Menu labels may differ
slightly from this guide. Look for the closest one.

---

## PC (RTX 5060 8GB VRAM, 32GB RAM, Windows)

### 1. Update the NVIDIA driver
RTX 50 cards need a recent driver.
1. Install the **NVIDIA App** from nvidia.com (or GeForce Experience), update the driver.
2. Check in cmd: `nvidia-smi`. It must show the RTX 5060 without errors.

### 2. Install LM Studio
1. Go to **lmstudio.ai**, download **Windows x64**, run the installer.
2. Start it, skip the onboarding model download.

### 3. Pick the CUDA runtime
1. Open settings, **Runtime** section (Ctrl+Shift+R).
2. Select the **CUDA 12** llama.cpp runtime (not Vulkan, not CPU), update it to the latest.

### 4. Download the model
1. **Discover** tab, search `qwen3-coder-30b-a3b abliterated`.
2. Pick a **GGUF** build, **Q4_K_M** (about 18GB). Choose the upload with the most downloads.

### 5. Load the model with these settings
| Setting | Value | Why |
|---|---|---|
| GPU offload | max | everything that fits goes on the GPU |
| Force Model Expert Weights onto CPU | **on** | experts go in RAM, the rest in 8GB VRAM |
| Context length | 16384 | more context eats VRAM |
| Flash attention | on | less VRAM for context |

Close Chrome, games and other heavy apps first. The model takes about 18GB of
the 32GB RAM and Windows needs 4 to 6GB.

Expect roughly 15 to 25 tokens/s. That is an estimate, not a promise.

### 6. Start the server
LM Studio Bionic: settings > **Local Models > Local Model API**.
1. **Just-in-time model loading**: off.
2. **Local API server**: on. Note the port in Base URL (Bionic uses **1235**).
3. Copy the model's **API identifier**. That goes into `PC_MODEL` on the Pi.

### 7. Expose it to the network
Bionic only listens on `127.0.0.1` and has no "Serve on Local Network" option.
Forward port 1234 from the network to it. **PowerShell as administrator**:
```powershell
netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=1234 connectaddress=127.0.0.1 connectport=1235
New-NetFirewallRule -DisplayName "LM Studio 1234" -Direction Inbound -Protocol TCP -LocalPort 1234 -Action Allow
Get-NetConnectionProfile
```
If the **Ethernet** connection says `NetworkCategory : Public`, make it private
(Radmin VPN sometimes causes this):
```powershell
Set-NetConnectionProfile -InterfaceAlias "Ethernet" -NetworkCategory Private
```
The forward survives reboots. If you change LM Studio's port, delete it with
`netsh interface portproxy delete v4tov4 listenaddress=0.0.0.0 listenport=1234`
and add it again. If netstat shows nothing on 1234, run `Start-Service iphlpsvc`.

If `curl http://127.0.0.1:1234/v1/models` works on the PC but the Pi times out
with "0 bytes received", the forwarding service has jammed:
`Restart-Service iphlpsvc` (PowerShell as administrator).

### 8. Stop it from sleeping
Settings > System > Power > **Sleep: Never** (when plugged in).

### 9. Test
In cmd:
```bash
curl http://localhost:1235/v1/models
netstat -an | findstr 1234
```
The curl must list the model. netstat must show `0.0.0.0:1234`.

---

## Mac (MacBook Pro M5, 16GB)

### 1. Install LM Studio
1. Open **lmstudio.ai** on the Mac itself, it offers the macOS (Apple Silicon) version.
2. Open the `.dmg`, drag LM Studio into **Applications**, start it.
3. Skip the onboarding model download if it offers one. We pick our own.

### 2. Download the model
1. Open the **Discover** tab (magnifying glass).
2. Search `qwen3.5 abliterated`, clear filters.
3. Pick **Huihui-Qwen3.5-9B-abliterated-GGUF** (mradermacher), **Q5_K_M** (7.44GB)
   Q6_K (8.28GB) is too close to the GPU limit. Runs on the Metal llama.cpp engine.
   There is no Qwen3.5 14B. 27B and 35B-A3B do not fit: macOS only lets
   the GPU use about 10 to 11GB of the 16GB.
   Do not use `Qwen3.5-9B-abliterated-MLX-4bit` (lukey03): LM Studio's MLX engine
   fails with "Model type qwen3_5_text not supported".
4. Model defaults (gear in Library): context 16384, Max Concurrent Predictions 1,
   temperature 0.7, top K 20, top P 0.8, repeat penalty 1.05.

### 3. Load the model
1. Click the model picker at the top, choose the model.
2. Context length: **16384** to start.
3. Wait for it to finish loading.

### 4. Start the server
1. Open the **Developer** tab.
2. Server settings: port **1234**, turn on **Serve on Local Network**.
3. Turn **off** Just-in-Time model loading. Then `/health` shows what is
   actually loaded, not everything on disk.
4. Click **Start Server**.
5. Copy the model's **API identifier**. That goes into `MAC_MODEL` on the Pi.

### 5. Firewall
System Settings > Network > Firewall. If it is on: **Options**, add LM Studio,
set to **Allow incoming connections**.

### 6. Stop it from sleeping
A sleeping Mac serves nothing.
- Keep it **plugged in** with the **lid open**.
- System Settings > Battery > Options: turn on
  **Prevent automatic sleeping on power adapter when the display is off**.
- Or, while it serves, run in Terminal: `caffeinate -s`

### 7. Get the name and test
The Mac needs a working connection to the same network as the Pi. If WiFi
is flaky, a USB-C to Ethernet adapter fixes it for good.

```bash
scutil --get LocalHostName
curl http://localhost:1234/v1/models
```
The name goes into `MAC_URL=http://<name>.local:1234` on the Pi.
The curl must list the model.

---

## Final check from the Pi

```bash
curl -m 3 http://192.168.111.13:1234/v1/models
curl -m 3 http://<mac-name>.local:1234/v1/models
```
Each must list a model (skip the Mac line until the Mac is done). Then put the values in `.env`:
```
MAC_URL=http://<mac-name>.local:1234
PC_URL=http://192.168.111.13:1234
MAC_MODEL=<mac API identifier>
PC_MODEL=<pc API identifier>
```
Restart `./run.sh` and check `/health`.

| Error in /health | Meaning |
|---|---|
| cannot connect | server not started, or Serve on Local Network is off |
| timeout | firewall, wrong IP, or the machine is asleep |
| up but wrong model | API identifier in `.env` does not match |

## After every reboot
LM Studio does not start serving by itself unless you set it to. Either open it,
load the model and start the server by hand, or look in LM Studio's app settings
for an option to run the server on login.
