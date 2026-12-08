import { test, expect } from "@playwright/test";

test.describe("DE Chatbot & AI Assistant E2E", () => {
  test.beforeEach(async ({ page }) => {
    await page.addInitScript(() => {
      window.localStorage.setItem("dataextraction_token", "mock-jwt-test-token");
      window.localStorage.setItem(
        "dataextraction_user",
        JSON.stringify({
          id: "usr-test-01",
          name: "Staff Test Engineer",
          email: "admin@dataextraction.com",
          role: "ADMIN",
        })
      );
    });
  });

  test("DE Chatbot (/chat) runs Company and Contact AI searches without console errors", async ({ page }) => {
    const consoleErrors: string[] = [];
    page.on("console", (msg) => {
      if (msg.type() === "error") {
        consoleErrors.push(msg.text());
      }
    });

    await page.goto("/chat");
    await expect(page).toHaveTitle(/DE Chatbot/i);

    const searchBox = page.getByRole("textbox", { name: /Enterprise AI natural language search/i });
    await expect(searchBox).toBeVisible();

    const chatSearchPromise = page.waitForResponse(
      (res) => res.url().includes("/api/ai/chat-search") && res.request().method() === "POST"
    );
    await searchBox.fill("Healthcare companies in California");
    await searchBox.press("Enter");

    const chatRes = await chatSearchPromise;
    expect(chatRes.status()).toBe(200);
    await expect(page.locator("main")).toContainText(/organizations/i);

    // Switch to Contacts mode and run a saved executive search
    await page.getByRole("radio", { name: "Contacts" }).click();
    const peopleSearchPromise = page.waitForResponse(
      (res) => res.url().includes("/api/search/people") && res.request().method() === "POST"
    );
    await page.getByRole("button", { name: "California CTOs" }).click();

    const peopleRes = await peopleSearchPromise;
    expect(peopleRes.status()).toBe(200);
    await expect(page.locator("main")).toContainText(/contacts/i);

    expect(consoleErrors).toEqual([]);
  });

  test("DE AI Assistant (/chat/assistant) initializes session and renders workspace", async ({ page }) => {
    const sessionPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/chat/sessions") && res.request().method() === "POST"
    );

    await page.goto("/chat/assistant");
    await expect(page).toHaveTitle(/DE AI Assistant/i);

    const sessionRes = await sessionPromise;
    expect([200, 201]).toContain(sessionRes.status());
    await expect(page.locator("main")).toContainText(/DataExtraction AI Assistant/i);
  });
});
