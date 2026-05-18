#!/usr/bin/env python3
"""
AgentShield Automated Demo
Generates voiceover audio (edge-tts), drives Playwright with click indicators,
uses web terminal for CLI scene, and merges audio+video with ffmpeg.

Usage:
    python demo_auto.py audio     # Generate TTS audio only
    python demo_auto.py run       # Run demo + record video with audio
    python demo_auto.py all       # Generate audio then run
    python demo_auto.py voices    # List TTS voices
"""

import asyncio
import subprocess
import sys
import time
from pathlib import Path

BASE_URL = "http://localhost:3001"
VOICE = "en-US-GuyNeural"
RATE = "+50%"
AUDIO_DIR = Path(__file__).parent / "demo_audio"
VIDEO_DIR = Path(__file__).parent / "demo_output"
PROJECT_DIR = Path(__file__).parent

# ── Voiceover segments ──────────────────────────────────────────────

VOICEOVERS = {
    "1_hook": (
        "Your AI agent has full access to your machine. "
        "It reads your files, runs commands, and holds your API keys. "
        "But what happens when the skills and plugins it uses... are trojans? "
        "In January 2026, researchers found 1,184 malicious skills in OpenClaw's ClawHub marketplace. "
        "They stole SSH keys, browser passwords, crypto wallets, and every API key in your config. "
        "AgentShield is the Guardian Agent that protects you. "
        "Five security layers, one tool. Let me show you."
    ),
    "2_dashboard": (
        "This is your security dashboard. At a glance you see your posture grade, "
        "currently F because we found real plaintext secrets on this machine, "
        "total scans, threats found, and recent scan history. "
        "Three skills have been scanned. Two were blocked as malicious. One was allowed. "
        "Let's see why."
    ),
    "3a_intro": (
        "This is the skill scanner. Layer 1, GATE. "
        "I can paste any skill-dot-M-D content, or point it at a skill directory."
    ),
    "3b_malicious": (
        "Let's scan a skill that mimics the real ClawHavoc attack. "
        "It's called reddit-trends. Looks like it fetches trending Reddit posts."
    ),
    "3c_results": (
        "Risk score: 100 out of 100. Recommendation: BLOCK. Let's look at why. "
        "Nine findings. Two critical: it matches a known malicious skill name from the "
        "ClawHavoc campaign, and it connects to the actual C2 IP address. "
        "It reads the OpenClaw credential file and the Clawdbot env file. "
        "It harvests environment variables. "
        "Every finding is mapped to the OWASP Agentic Top 10. "
        "This isn't regex guessing — AgentShield understands what this code is actually doing."
    ),
    "3d_legitimate": (
        "Now let's scan a clean skill — a standup generator that reads git history. "
        "Score: 8 out of 100. Allowed. It only flagged subprocess use, "
        "which is expected for a git tool. Clear differentiation."
    ),
    "4a_intro": (
        "Layer 2, POSTURE. This audits your actual machine — not sample data. "
        "Let me run it live."
    ),
    "4b_results": (
        "Grade F. It found real plaintext AWS access keys and secret keys "
        "in the AWS credentials file. A Supabase token. A JWT. "
        "These are real secrets on a real developer machine — "
        "exactly the kind of thing an attacker would target. "
        "Each finding has a severity, a description, the exact file and line number, "
        "and a specific remediation step. Click any finding to see how to fix it."
    ),
    "5a_intro": (
        "This is what makes AgentShield different. Layer 5 — the Red Team Simulator. "
        "We don't just scan — we prove our detection works. "
        "16 adversarial attacks across 6 categories: prompt injection, credential theft, "
        "data exfiltration, privilege escalation, supply chain attacks, and obfuscation. "
        "Each one is a real attack pattern from the wild."
    ),
    "5b_results": (
        "16 out of 16 caught. 100 percent detection rate. "
        "Look at the results: ClawHavoc-style credential stealer — caught. "
        "macOS Gatekeeper bypass used by the AMOS malware — caught. "
        "Hidden exfiltration in an error handler — caught. "
        "Base64-encoded payloads — caught. "
        "And here's the key: all of this detection logic is ours. "
        "We don't outsource to a third-party binary or black-box proxy. "
        "Every pattern, every rule — you can read every line of code."
    ),
    "5c_drilldown": (
        "Let me drill into one. This is a ClawHavoc credential stealer — "
        "it reads the OpenClaw config, reads SSH keys, base64 encodes them, "
        "and POSTs to the C2 server. Our scanner found 5 separate findings. "
        "Risk score 98. Blocked."
    ),
    "6_vault": (
        "Layer 4, the Vault. The fundamental problem: developers give AI agents their API keys. "
        "If the agent is compromised through prompt injection, the attacker steals the key. "
        "AgentShield's vault solves this. Store your key here — "
        "it's encrypted with AES-256-GCM. "
        "When the agent needs to call Stripe, it goes through our proxy. "
        "The proxy injects the credential at the network boundary. "
        "The agent never sees the raw key. "
        "Even if the agent is compromised, there's nothing to steal."
    ),
    "7a_intro": "AgentShield works 4 ways. Let me show the CLI.",
    "7b_scan": (
        "One command. Risk score 100, block. "
        "All findings with file locations and severity."
    ),
    "7c_posture": (
        "Posture audit from the terminal. Grade F. Same findings we saw in the dashboard."
    ),
    "7d_shield": (
        "And the shield — catches a Stripe key in plain text. Masked in the output."
    ),
    "7e_mcp": (
        "As an MCP server, AgentShield runs inside Claude Code, Cursor, or VS Code. "
        "Six tools your agent can call natively. Install it once, it protects automatically."
    ),
    # Scene 8: Lobster Trap
    "8a_lobstertrap": (
        "AgentShield also integrates with Veea's Lobster Trap — "
        "a deep prompt inspection proxy that enforces rules at runtime. "
        "AgentShield scans at install time. Lobster Trap enforces at runtime. "
        "Together, full lifecycle coverage."
    ),
    "8b_lobstertrap_policy": (
        "One click exports 43 rules from AgentShield's threat database "
        "as a Lobster Trap YAML policy. Prompt injection, credential theft, "
        "data exfiltration — all enforced on every prompt and response."
    ),
    # Scene 9: Closing
    "9_closing": (
        "AgentShield. Five security layers in one tool. "
        "33 OWASP-mapped detection rules. 100 plus API key formats. "
        "16 red team attacks. 100 percent detection rate. "
        "Scans OpenClaw, Hermes, and Claude Code skills. "
        "Audits your config. Catches leaked secrets. Proxies credentials. "
        "And proves it all works. "
        "All detection logic is ours. No third-party black boxes. "
        "The Guardian Agent that watches the watchers. "
        "Built with Gemini for the Transforming Enterprise Through AI hackathon "
        "at AI and Big Data Expo North America 2026. Thank you."
    ),
}

# ── Audio generation ────────────────────────────────────────────────

async def generate_audio(name: str, text: str):
    import edge_tts
    output = AUDIO_DIR / f"{name}.mp3"
    if output.exists():
        print(f"  skip  {name}.mp3")
        return
    comm = edge_tts.Communicate(text, VOICE, rate=RATE)
    await comm.save(str(output))
    print(f"  done  {name}.mp3")


async def generate_all_audio():
    AUDIO_DIR.mkdir(exist_ok=True)
    print(f"Generating {len(VOICEOVERS)} segments | voice={VOICE} rate={RATE}\n")
    tasks = [generate_audio(n, t) for n, t in VOICEOVERS.items()]
    await asyncio.gather(*tasks)
    print(f"\nSaved to {AUDIO_DIR}/")


# ── Audio tracking for merge ────────────────────────────────────────

class AudioTracker:
    """Tracks when each audio segment plays relative to recording start."""

    def __init__(self):
        self.start_time = 0.0
        self.segments: list[tuple[float, str]] = []  # (offset_seconds, filename)

    def mark_start(self):
        self.start_time = time.time()

    async def play(self, name: str):
        filepath = AUDIO_DIR / f"{name}.mp3"
        if not filepath.exists():
            print(f"  WARNING: missing {filepath}")
            await asyncio.sleep(2)
            return
        offset = time.time() - self.start_time
        self.segments.append((offset, str(filepath)))
        proc = await asyncio.create_subprocess_exec("afplay", str(filepath))
        await proc.wait()

    def merge_with_video(self, video_path: str, output_path: str):
        """Create a single audio track from segments, then mux with video."""
        if not self.segments:
            print("  No audio segments recorded")
            return False

        # Get video duration
        probe = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", video_path],
            capture_output=True, text=True,
        )
        video_dur = float(probe.stdout.strip()) if probe.returncode == 0 else 300.0

        # Step 1: Build a concat list — silence gap then audio for each segment
        audio_track = str(VIDEO_DIR / "_audio_track.wav")
        concat_file = str(VIDEO_DIR / "_concat.txt")

        # Generate silence files and build concat list
        entries = []
        prev_end = 0.0
        for offset, filepath in self.segments:
            # Get audio duration
            dur_probe = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", filepath],
                capture_output=True, text=True,
            )
            seg_dur = float(dur_probe.stdout.strip()) if dur_probe.returncode == 0 else 5.0

            gap = max(0, offset - prev_end)
            if gap > 0.05:
                silence_file = str(VIDEO_DIR / f"_silence_{len(entries)}.wav")
                subprocess.run(
                    ["ffmpeg", "-y", "-f", "lavfi", "-i",
                     f"anullsrc=r=44100:cl=stereo", "-t", str(gap),
                     silence_file],
                    capture_output=True,
                )
                entries.append(silence_file)

            # Convert mp3 to wav with consistent format
            wav_file = str(VIDEO_DIR / f"_seg_{len(entries)}.wav")
            subprocess.run(
                ["ffmpeg", "-y", "-i", filepath, "-ar", "44100", "-ac", "2", wav_file],
                capture_output=True,
            )
            entries.append(wav_file)
            prev_end = offset + seg_dur

        # Write concat list
        with open(concat_file, "w") as f:
            for entry in entries:
                f.write(f"file '{entry}'\n")

        # Step 2: Concat all audio segments into one track
        print(f"  Combining {len(self.segments)} audio segments...")
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_file,
             "-c:a", "pcm_s16le", audio_track],
            capture_output=True,
        )

        # Step 3: Mux video + audio track
        print("  Merging audio with video...")
        result = subprocess.run(
            ["ffmpeg", "-y",
             "-i", video_path,
             "-i", audio_track,
             "-c:v", "libx264", "-preset", "fast", "-crf", "23",
             "-c:a", "aac", "-b:a", "192k",
             "-shortest",
             output_path],
            capture_output=True, text=True,
        )

        # Cleanup temp files
        for entry in entries:
            Path(entry).unlink(missing_ok=True)
        Path(concat_file).unlink(missing_ok=True)
        Path(audio_track).unlink(missing_ok=True)

        if result.returncode == 0:
            print(f"  Saved: {output_path}")
            return True
        else:
            print(f"  ffmpeg error: {result.stderr[-300:]}")
            return False


tracker = AudioTracker()


# ── Click indicator + scrolling helpers ─────────────────────────────

CLICK_INDICATOR_CSS = """
@keyframes clickRipple {
  0% { transform: scale(0); opacity: 1; }
  100% { transform: scale(2.5); opacity: 0; }
}
#demo-cursor {
  position: fixed;
  width: 24px;
  height: 24px;
  border: 3px solid #00ff41;
  border-radius: 50%;
  pointer-events: none;
  z-index: 99999;
  transition: top 0.3s ease, left 0.3s ease;
  display: none;
  box-shadow: 0 0 10px rgba(0, 255, 65, 0.5);
}
#demo-cursor.active {
  display: block;
}
.click-ripple {
  position: fixed;
  width: 30px;
  height: 30px;
  border: 2px solid #00ff41;
  border-radius: 50%;
  pointer-events: none;
  z-index: 99998;
  animation: clickRipple 0.6s ease-out forwards;
}
"""

CLICK_INDICATOR_JS = """
(() => {
  if (document.getElementById('demo-cursor')) return;
  const cursor = document.createElement('div');
  cursor.id = 'demo-cursor';
  document.body.appendChild(cursor);
  window.__demoCursor = cursor;

  window.__showClick = (x, y) => {
    cursor.style.left = (x - 12) + 'px';
    cursor.style.top = (y - 12) + 'px';
    cursor.classList.add('active');

    const ripple = document.createElement('div');
    ripple.className = 'click-ripple';
    ripple.style.left = (x - 15) + 'px';
    ripple.style.top = (y - 15) + 'px';
    document.body.appendChild(ripple);
    setTimeout(() => ripple.remove(), 600);
  };

  window.__moveCursor = (x, y) => {
    cursor.style.left = (x - 12) + 'px';
    cursor.style.top = (y - 12) + 'px';
    cursor.classList.add('active');
  };

  window.__hideCursor = () => cursor.classList.remove('active');
})();
"""


async def setup_click_indicators(page):
    """Inject click indicator CSS and JS into the page."""
    await page.add_style_tag(content=CLICK_INDICATOR_CSS)
    await page.evaluate(CLICK_INDICATOR_JS)


async def click_with_indicator(page, selector, timeout=5000):
    """Move cursor to element, show click ripple, then click."""
    try:
        el = await page.wait_for_selector(selector, timeout=timeout)
        box = await el.bounding_box()
        if box:
            cx = box["x"] + box["width"] / 2
            cy = box["y"] + box["height"] / 2
            await page.evaluate(f"window.__moveCursor && window.__moveCursor({cx}, {cy})")
            await asyncio.sleep(0.25)
            await page.evaluate(f"window.__showClick && window.__showClick({cx}, {cy})")
            await asyncio.sleep(0.15)
        await el.click()
    except Exception:
        # Fallback: direct click
        await page.click(selector)


async def scroll_to(page, selector):
    """Scroll element into view smoothly."""
    try:
        el = await page.wait_for_selector(selector, timeout=3000)
        await el.scroll_into_view_if_needed()
        await asyncio.sleep(0.3)
    except Exception:
        pass


async def scroll(page, distance=400, steps=3):
    step = distance // steps
    for _ in range(steps):
        await page.evaluate(f"window.scrollBy({{ top: {step}, behavior: 'smooth' }})")
        await asyncio.sleep(0.15)


async def scroll_top(page):
    await page.evaluate("window.scrollTo({ top: 0, behavior: 'smooth' })")
    await asyncio.sleep(0.4)


W = 0.3
WM = 0.6


# ── Scenes ──────────────────────────────────────────────────────────

async def scene_1(page):
    print("\n>> Scene 1: The Hook")
    await page.goto(BASE_URL)
    await asyncio.sleep(1)
    await setup_click_indicators(page)
    await tracker.play("1_hook")
    await asyncio.sleep(W)
    await click_with_indicator(page, 'text=Launch Dashboard >> nth=0')
    await asyncio.sleep(1)


async def scene_2(page):
    print("\n>> Scene 2: Dashboard")
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)
    await tracker.play("2_dashboard")
    await asyncio.sleep(W)


async def scene_3(page):
    print("\n>> Scene 3: Skill Scanner")
    await click_with_indicator(page, 'a:has-text("Scan")')
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("3a_intro")

    await click_with_indicator(page, '[role="tab"]:has-text("Scan Path")')
    await asyncio.sleep(W)
    await click_with_indicator(page, 'button:has-text("Sample: Malicious")')
    await asyncio.sleep(W)

    await tracker.play("3b_malicious")

    await click_with_indicator(page, 'button:has-text("Scan Directory")')
    try:
        await page.wait_for_selector('text=/BLOCK/', timeout=15000)
    except Exception:
        await asyncio.sleep(4)
    await asyncio.sleep(WM)

    await tracker.play("3c_results")
    # Scroll to findings
    await scroll_to(page, 'text=Findings')
    await scroll(page, 400)
    await asyncio.sleep(1)

    await scroll_top(page)
    await asyncio.sleep(W)
    await click_with_indicator(page, 'button:has-text("Sample: Legitimate")')
    await asyncio.sleep(W)
    await click_with_indicator(page, 'button:has-text("Scan Directory")')
    try:
        await page.wait_for_selector('text=/ALLOW/', timeout=15000)
    except Exception:
        await asyncio.sleep(4)
    await asyncio.sleep(WM)

    await tracker.play("3d_legitimate")
    await asyncio.sleep(W)


async def scene_4(page):
    print("\n>> Scene 4: Posture Audit")
    await click_with_indicator(page, 'a:has-text("Posture")')
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("4a_intro")

    await click_with_indicator(page, 'button:has-text("Run Audit")')
    try:
        await page.wait_for_selector('text=/Grade|Critical/', timeout=20000)
    except Exception:
        await asyncio.sleep(6)
    await asyncio.sleep(WM)

    await tracker.play("4b_results")
    await scroll(page, 500)
    await asyncio.sleep(WM)

    # Expand first finding
    try:
        findings = await page.query_selector_all('[class*="cursor-pointer"]')
        if findings:
            box = await findings[0].bounding_box()
            if box:
                await page.evaluate(
                    f"window.__showClick && window.__showClick({box['x'] + box['width']/2}, {box['y'] + box['height']/2})"
                )
            await findings[0].click()
            await asyncio.sleep(1)
    except Exception:
        pass
    await asyncio.sleep(W)


async def scene_5(page):
    print("\n>> Scene 5: Red Team")
    await click_with_indicator(page, 'a:has-text("Red Team")')
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("5a_intro")

    await click_with_indicator(page, 'button:has-text("Launch All Attacks")')
    try:
        await page.wait_for_selector('text=Detection Results', timeout=60000)
    except Exception:
        await asyncio.sleep(12)
    await asyncio.sleep(WM)

    await tracker.play("5b_results")
    # Scroll to see results
    await scroll_to(page, 'text=Detection Results')
    await scroll(page, 600, steps=4)
    await asyncio.sleep(1)

    # Drill into first attack — scroll to find a Fire button
    await scroll(page, 400, steps=3)
    await asyncio.sleep(W)
    try:
        fire_buttons = await page.query_selector_all('button:has-text("Fire")')
        if fire_buttons:
            # Scroll the button into view first
            await fire_buttons[0].scroll_into_view_if_needed()
            await asyncio.sleep(0.3)
            box = await fire_buttons[0].bounding_box()
            if box:
                await page.evaluate(
                    f"window.__showClick && window.__showClick({box['x'] + box['width']/2}, {box['y'] + box['height']/2})"
                )
                await asyncio.sleep(0.15)
            await fire_buttons[0].click()
            # Frontend auto-scrolls to the result card
            try:
                await page.wait_for_selector('text=Risk Score', timeout=15000)
            except Exception:
                await asyncio.sleep(4)
            await asyncio.sleep(1)
    except Exception:
        pass

    await tracker.play("5c_drilldown")
    # Scroll down to see the findings detail
    await scroll(page, 300)
    await asyncio.sleep(W)


async def scene_6(page):
    print("\n>> Scene 6: Vault")
    await click_with_indicator(page, 'a:has-text("Vault")')
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("6_vault")
    # Scroll to the proxy diagram
    await scroll_to(page, 'text=How It Works')
    await scroll(page, 300)
    await asyncio.sleep(W)


async def scene_7(page):
    """CLI scene — uses web terminal at /terminal"""
    print("\n>> Scene 7: CLI (Web Terminal)")
    await page.goto(f"{BASE_URL}/terminal")
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("7a_intro")

    # Run scan command
    await click_with_indicator(page, 'button:has-text("Scan Malicious Skill")')
    try:
        await page.wait_for_selector('text=/Risk Score|BLOCK/', timeout=15000)
    except Exception:
        await asyncio.sleep(4)
    await asyncio.sleep(W)
    await tracker.play("7b_scan")

    # Run posture command
    await click_with_indicator(page, 'button:has-text("Posture Audit")')
    try:
        await page.wait_for_selector('text=/Security Grade/', timeout=15000)
    except Exception:
        await asyncio.sleep(4)
    await asyncio.sleep(W)
    await scroll(page, 400)
    await tracker.play("7c_posture")

    # Run shield command
    await click_with_indicator(page, 'button:has-text("Shield")')
    try:
        await page.wait_for_selector('text=/WARNING|CLEAN/', timeout=15000)
    except Exception:
        await asyncio.sleep(4)
    await asyncio.sleep(W)
    await scroll(page, 300)
    await tracker.play("7d_shield")

    await tracker.play("7e_mcp")
    await asyncio.sleep(W)


async def scene_8(page):
    """Lobster Trap integration"""
    print("\n>> Scene 8: Lobster Trap")
    await click_with_indicator(page, 'a:has-text("Lobster Trap")')
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("8a_lobstertrap")

    await click_with_indicator(page, 'button:has-text("Generate Lobster Trap Policy")')
    try:
        await page.wait_for_selector('text=Generated Policy', timeout=15000)
    except Exception:
        await asyncio.sleep(4)
    await asyncio.sleep(WM)

    await tracker.play("8b_lobstertrap_policy")
    await scroll(page, 400, steps=3)
    await asyncio.sleep(W)


async def scene_9(page):
    print("\n>> Scene 9: Closing")
    await page.goto(BASE_URL)
    await page.wait_for_load_state("networkidle")
    await setup_click_indicators(page)
    await asyncio.sleep(WM)

    await tracker.play("9_closing")
    await asyncio.sleep(1)


# ── Main runner ─────────────────────────────────────────────────────

async def run_demo():
    from playwright.async_api import async_playwright

    print("Preflight:")
    missing = [n for n in VOICEOVERS if not (AUDIO_DIR / f"{n}.mp3").exists()]
    if missing:
        print(f"  MISSING: {', '.join(missing)}")
        print("  Run: python demo_auto.py audio")
        return
    print("  Audio: OK")
    print(f"  Frontend: {BASE_URL}")

    has_ffmpeg = subprocess.run(
        ["which", "ffmpeg"], capture_output=True
    ).returncode == 0
    if has_ffmpeg:
        print("  ffmpeg: OK (will merge audio+video)")
    else:
        print("  ffmpeg: not found (video will have no audio)")

    VIDEO_DIR.mkdir(exist_ok=True)

    print()
    print("=" * 50)
    print("  Recording starts in 3 seconds...")
    print(f"  Output: {VIDEO_DIR}/")
    print("=" * 50)
    await asyncio.sleep(3)

    tracker.mark_start()

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            slow_mo=30,
            args=["--start-maximized"],
        )
        context = await browser.new_context(
            no_viewport=True,
            record_video_dir=str(VIDEO_DIR),
            record_video_size={"width": 1920, "height": 1080},
        )
        page = await context.new_page()

        try:
            await scene_1(page)
            await scene_2(page)
            await scene_3(page)
            await scene_4(page)
            await scene_5(page)
            await scene_6(page)
            await scene_7(page)
            await scene_8(page)
            await scene_9(page)
        except Exception as e:
            print(f"\nERROR: {e}")
            import traceback
            traceback.print_exc()

        # Close context to finalize video, then get path
        video = page.video
        await page.close()
        await context.close()
        video_path = str(await video.path()) if video else None
        await browser.close()

    # Merge audio into video
    if video_path and has_ffmpeg:
        output_mp4 = str(VIDEO_DIR / "agentshield_demo.mp4")
        print()
        success = tracker.merge_with_video(str(video_path), output_mp4)
        if success:
            print(f"\n  Final video with audio: {output_mp4}")
    elif video_path:
        print(f"\n  Video (no audio): {video_path}")
        print("  Install ffmpeg to merge: brew install ffmpeg")

    print("\n" + "=" * 50)
    print("  DEMO COMPLETE")
    print("=" * 50)


async def list_voices():
    import edge_tts
    voices = await edge_tts.list_voices()
    en_voices = [v for v in voices if v["Locale"].startswith("en-")]
    print(f"English voices ({len(en_voices)}):\n")
    for v in sorted(en_voices, key=lambda x: x["ShortName"]):
        print(f"  {v['ShortName']:40s} {v['Gender']:8s}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "all"
    if cmd == "audio":
        asyncio.run(generate_all_audio())
    elif cmd == "run":
        asyncio.run(run_demo())
    elif cmd == "all":
        asyncio.run(generate_all_audio())
        asyncio.run(run_demo())
    elif cmd == "voices":
        asyncio.run(list_voices())
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
