import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";
import { session } from "@web/session";
import { _t } from "@web/core/l10n/translation";

const TURNSTILE_URL = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";
const FIELDS = ["vat", "company_name", "street", "zip", "city", "doy"];

function loadTurnstile() {
    if (window.turnstile) {
        return Promise.resolve();
    }
    return new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = TURNSTILE_URL;
        script.onload = resolve;
        script.onerror = reject;
        document.head.appendChild(script);
    });
}

/** «Συμπλήρωση από ΑΑΔΕ» next to the checkout's VAT field, behind Cloudflare Turnstile. */
export class AadeCheckoutLookup extends Interaction {
    static selector = ".o_aade_checkout";
    dynamicContent = {
        ".o_aade_lookup_btn": { "t-on-click": this.lookup },
    };

    async willStart() {
        await loadTurnstile();
    }

    start() {
        this.token = null;
        this.widgetId = window.turnstile.render(this.el.querySelector(".o_aade_turnstile"), {
            sitekey: session.turnstile_site_key,
            action: "aade_lookup",
            appearance: "interaction-only",
            callback: (token) => (this.token = token),
            "expired-callback": () => (this.token = null),
            "error-callback": () => {
                this.el.querySelector(".o_aade_message").textContent =
                    _t("Ο έλεγχος ασφαλείας απέτυχε, ανανεώστε τη σελίδα.");
            },
        });
    }

    async lookup() {
        const form = this.el.closest("form");
        const message = this.el.querySelector(".o_aade_message");
        if (!this.token) {
            message.textContent = _t("Περιμένετε λίγο τον έλεγχο ασφαλείας και ξαναπατήστε.");
            return;
        }
        const token = this.token;
        this.token = null;
        window.turnstile.reset(this.widgetId);  // a token is good for one lookup
        const result = await this.waitFor(rpc("/shop/aade_lookup", {
            vat: form.querySelector("[name=vat]").value,
            turnstile_token: token,
        }));
        if (result.error) {
            message.textContent = result.error;
            return;
        }
        for (const name of FIELDS) {
            const input = form.querySelector(`[name=${name}]`);
            if (input && result[name]) {
                input.value = result[name];
                input.dispatchEvent(new Event("change", { bubbles: true }));
            }
        }
        message.textContent = result.warning || _t("Τα στοιχεία συμπληρώθηκαν από την ΑΑΔΕ.");
    }

    destroy() {
        if (this.widgetId !== undefined) {
            window.turnstile.remove(this.widgetId);
        }
    }
}

registry.category("public.interactions").add("skarlas_website.aade_checkout", AadeCheckoutLookup);
