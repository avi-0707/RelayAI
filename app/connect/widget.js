/**
 * RelayAI Connect SDK v1.0
 * Ultra-lightweight Vanilla JS embed script (< 5KB)
 * Automatically discovers forms, extracts lead data, and pushes to RelayAI.
 */

(function () {
    const RelayAI = {
      config: {
        workspace: document.currentScript?.getAttribute("data-workspace") || "",
        publicKey: document.currentScript?.getAttribute("data-public-key") || "",
        apiEndpoint: "https://relayai.app/api/v1/connect/collect", // Will be overridden in dev
      },
      
      init: function (options = {}) {
        this.config = { ...this.config, ...options };
        if (!this.config.workspace) {
          console.error("[RelayAI] Workspace ID is missing.");
          return;
        }
        console.log("[RelayAI] Connect SDK Initialized. Workspace:", this.config.workspace);
        this.autoDiscoverForms();
      },
  
      autoDiscoverForms: function () {
        document.addEventListener("submit", (e) => {
          if (e.target && e.target.tagName === "FORM") {
            e.preventDefault();
            this.captureForm(e.target);
          }
        });
      },
  
      captureForm: function (formElement) {
        const formData = new FormData(formElement);
        const data = Object.fromEntries(formData.entries());
        
        // Basic heuristic field extraction
        const payload = this._normalizeFields(data);
        this.sendPayload(payload, formElement);
      },
  
      _normalizeFields: function (data) {
        const normalized = { raw_data: { ...data }, metadata: this._getMetadata() };
        for (const [key, value] of Object.entries(data)) {
          const k = key.toLowerCase();
          if (k.includes("email")) normalized.email = value;
          else if (k.includes("phone") || k.includes("tel") || k.includes("mobile")) normalized.phone = value;
          else if (k.includes("name") || k.includes("first")) normalized.name = value;
          else if (k.includes("company") || k.includes("org")) normalized.company = value;
        }
        return normalized;
      },
  
      _getMetadata: function () {
        return {
          url: window.location.href,
          referrer: document.referrer,
          userAgent: navigator.userAgent,
          timezone: Intl.DateTimeFormat().resolvedOptions().timeZone,
          timestamp: new Date().toISOString()
        };
      },
  
      sendPayload: async function (payload, formElement = null) {
        try {
          const response = await fetch(this.config.apiEndpoint, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-Workspace-ID": this.config.workspace,
              "X-Public-Key": this.config.publicKey
            },
            body: JSON.stringify(payload)
          });
  
          if (response.ok) {
            console.log("[RelayAI] Lead captured successfully.");
            if (formElement) formElement.submit(); // Continue original submission if needed
          } else {
            console.error("[RelayAI] Failed to capture lead.", await response.text());
          }
        } catch (error) {
          console.error("[RelayAI] Network error during lead capture.", error);
        }
      }
    };
  
    // Auto-init if data attributes are present
    if (document.currentScript && document.currentScript.getAttribute("data-workspace")) {
      RelayAI.init();
    }
  
    window.RelayAI = RelayAI;
  })();
  
