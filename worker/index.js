// عَلَى المَحَكّ — password gate.
// Every request goes through this Worker first (assets.run_worker_first).
// Without a valid signed cookie, nothing from ./public is served: only the unlock page.
// The password lives in the GAME_PASSWORD secret (Cloudflare → Settings → Variables and secrets).

const COOKIE = "mahak_auth";
const ONE_YEAR = 60 * 60 * 24 * 365;

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const secret = env.GAME_PASSWORD;

    // Fail closed: no secret configured → nothing is served.
    if (!secret) {
      return html(page({ msg: "اللعبة لسّا مش جاهزة (ما في كلمة سر مضبوطة). تواصل مع ماهر." }), 503);
    }

    const good = await token(secret);

    if (url.pathname === "/unlock" && request.method === "POST") {
      const form = await request.formData().catch(() => null);
      const pin = String((form && form.get("pin")) || "").trim();
      if (pin && (await sameText(pin, secret))) {
        return new Response(null, {
          status: 303,
          headers: {
            Location: "/",
            "Set-Cookie": `${COOKIE}=${good}; Path=/; Max-Age=${ONE_YEAR}; HttpOnly; Secure; SameSite=Lax`,
            "Cache-Control": "no-store",
          },
        });
      }
      // Slow down guessing.
      await new Promise((r) => setTimeout(r, 1500));
      return html(page({ msg: "الكود غلط 🙈 جرّب كمان مرة.", bad: true }), 401);
    }

    if (url.pathname === "/logout") {
      return new Response(null, {
        status: 303,
        headers: { Location: "/", "Set-Cookie": `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` },
      });
    }

    const have = readCookie(request.headers.get("Cookie") || "", COOKIE);
    if (!have || !(await sameText(have, good))) {
      const wantsPage = request.method === "GET" && (request.headers.get("Accept") || "").includes("text/html");
      if (wantsPage) return html(page({}), 401);
      return new Response("Locked", { status: 401, headers: { "Cache-Control": "no-store" } });
    }

    // Unlocked: serve the game files, never cached by shared caches.
    const res = await env.ASSETS.fetch(request);
    const out = new Response(res.body, res);
    out.headers.set("Cache-Control", /\.(html|js)$|\/$/.test(new URL(request.url).pathname) ? "private, no-cache" : "private, max-age=3600");
    out.headers.set("X-Robots-Tag", "noindex, nofollow");
    return out;
  },
};

async function token(secret) {
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode("ala-almahak-v1"));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

// Constant-time comparison (hash both sides first so lengths match).
async function sameText(a, b) {
  const enc = new TextEncoder();
  const [ha, hb] = await Promise.all([crypto.subtle.digest("SHA-256", enc.encode(a)), crypto.subtle.digest("SHA-256", enc.encode(b))]);
  const x = new Uint8Array(ha), y = new Uint8Array(hb);
  let d = 0;
  for (let i = 0; i < x.length; i++) d |= x[i] ^ y[i];
  return d === 0;
}

function readCookie(header, name) {
  for (const part of header.split(";")) {
    const [k, ...v] = part.trim().split("=");
    if (k === name) return v.join("=");
  }
  return "";
}

function html(body, status = 200) {
  return new Response(body, {
    status,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Robots-Tag": "noindex, nofollow",
      "Referrer-Policy": "no-referrer",
    },
  });
}

function page({ msg = "", bad = false }) {
  return `<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>عَلَى المَحَكّ · السهرة الكبرى</title>
<style>
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;font-family:"Cairo","Segoe UI",Tahoma,sans-serif;background:radial-gradient(ellipse at 50% -10%,#3a2a6b 0%,#14102e 55%,#0a0818 100%);color:#f5f1e6;padding:24px}
.card{width:min(520px,100%);text-align:center}
h1{margin:0;font-size:clamp(48px,12vw,84px);line-height:1.1;color:#ffc94d;text-shadow:0 5px 0 #b9781a,0 14px 30px rgba(0,0,0,.5)}
.sub{font-size:clamp(20px,5vw,28px);font-weight:800;margin-top:6px}
.by{font-size:14px;opacity:.6;margin-top:4px}
p.why{margin:28px auto 18px;line-height:1.8;font-size:16px;color:#d6cff5;max-width:440px}
form{display:flex;gap:10px;justify-content:center;margin-top:8px}
input{width:190px;font-size:34px;letter-spacing:.35em;text-align:center;padding:10px 12px;border-radius:16px;border:2px solid #4a3f8a;background:#1c1740;color:#fff;outline:none}
input:focus{border-color:#ffc94d}
button{font-size:20px;font-weight:800;padding:0 22px;border-radius:16px;border:0;background:#ffc94d;color:#14102e;cursor:pointer;min-height:56px}
.msg{min-height:28px;margin-top:14px;font-weight:700;color:${bad ? "#ff8a80" : "#bfe8c8"}}
${bad ? ".card form{animation:shake .4s}@keyframes shake{25%{transform:translateX(8px)}50%{transform:translateX(-8px)}75%{transform:translateX(5px)}}" : ""}
.contact{margin-top:22px;font-size:15px;opacity:.75}
.corner{position:fixed;bottom:10px;right:14px;font-size:12px;opacity:.5}
</style>
</head>
<body>
<main class="card">
<h1>عَلَى المَحَكّ</h1>
<div class="sub">السهرة الكبرى</div>
<div class="by">من ماهر</div>
<p class="why">اللعبة محمية بكود لأنها فيها أصوات وموسيقى إلها حقوق، وهي للاستعمال الخاص بين العيلة والأصحاب.</p>
<form method="POST" action="/unlock" autocomplete="off">
<input name="pin" type="password" inputmode="numeric" pattern="[0-9]*" maxlength="12" placeholder="••••" aria-label="الكود" autofocus required>
<button type="submit">ادخل</button>
</form>
<div class="msg" role="status">${msg}</div>
<div class="contact">ما معك كود؟ تواصل مع ماهر.</div>
</main>
<div class="corner">من ماهر</div>
</body>
</html>`;
}
