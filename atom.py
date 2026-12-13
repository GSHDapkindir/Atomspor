import re
import requests

START_URL = "https://url24.link/AtomSporTV"
OUTPUT_FILE = "atom.m3u"

headers = {
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Accept-Language": "tr-TR,tr;q=0.8",
    "Connection": "keep-alive",
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36"
    ),
    "Referer": "https://url24.link/",
}


def get_base_domain():
    fallback = "https://www.atomsportv522.top/"
    try:
        r1 = requests.get(
            START_URL, headers=headers, allow_redirects=False, timeout=10
        )
        if "location" in r1.headers:
            r2 = requests.get(
                r1.headers["location"],
                headers=headers,
                allow_redirects=False,
                timeout=10,
            )
            if "location" in r2.headers:
                return r2.headers["location"].strip().rstrip("/")
        return fallback
    except Exception:
        return fallback


def get_channel_m3u8(channel_id, base_domain):
    try:
        matches_url = f"{base_domain}/matches?id={channel_id}"
        res = requests.get(matches_url, headers=headers, timeout=10)
        html = res.text

        fetch_match = re.search(r'fetch\(["\']([^"\']+)["\']', html)
        if not fetch_match:
            return None

        fetch_url = fetch_match.group(1).strip()
        if fetch_url.startswith("/"):
            fetch_url = f"{base_domain}{fetch_url}"
        if not fetch_url.endswith(channel_id):
            fetch_url = f"{fetch_url}{channel_id}"

        custom_headers = headers.copy()
        custom_headers["Origin"] = base_domain
        custom_headers["Referer"] = base_domain

        res2 = requests.get(fetch_url, headers=custom_headers, timeout=10)
        data = res2.text

        m3u8_match = re.search(r'"deismackanal"\s*:\s*"([^"]+)"', data)
        if not m3u8_match:
            m3u8_match = re.search(
                r'"(?:stream|url|source)"\s*:\s*"([^"]+\.m3u8[^"]*)"', data
            )

        if m3u8_match:
            return m3u8_match.group(1).replace("\\", "")
        return None
    except Exception:
        return None


def get_channels():
    tv_list = [
        ("bein-sports-1", "BEIN SPORTS 1"),
        ("bein-sports-2", "BEIN SPORTS 2"),
        ("bein-sports-3", "BEIN SPORTS 3"),
        ("bein-sports-4", "BEIN SPORTS 4"),
        ("s-sport", "S SPORT"),
        ("s-sport-2", "S SPORT 2"),
        ("tivibu-spor-1", "TİVİBU SPOR 1"),
        ("tivibu-spor-2", "TİVİBU SPOR 2"),
        ("tivibu-spor-3", "TİVİBU SPOR 3"),
        ("trt-spor", "TRT SPOR"),
        ("trt-yildiz", "TRT YILDIZ"),
        ("trt1", "TRT 1"),
        ("aspor", "ASPOR"),
    ]
    return [{"id": cid, "name": cname} for cid, cname in tv_list]


def main():
    base_domain = get_base_domain()
    channels = get_channels()
    working = []

    print(f"Ana Domain: {base_domain}")
    for idx, ch in enumerate(channels, start=1):
        print(f"{idx:2d}. {ch['name']}...", end=" ", flush=True)
        url = get_channel_m3u8(ch["id"], base_domain)
        if url:
            print("OK")
            ch["url"] = url
            working.append(ch)
        else:
            print("YOK")

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        for ch in working:
            f.write(
                f'#EXTINF:-1 tvg-id="{ch["id"]}" tvg-name="{ch["name"]}" '
                f'group-title="TV Kanalları",{ch["name"]}\n'
            )
            f.write(f"#EXTVLCOPT:http-referrer={base_domain}\n")
            f.write(f'#EXTVLCOPT:http-user-agent={headers["User-Agent"]}\n')
            f.write(ch["url"] + "\n")

    print(f"Tamamlandı: {len(working)} kanal {OUTPUT_FILE} dosyasına yazıldı.")


if __name__ == "__main__":
    main()
