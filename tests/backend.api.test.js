const request = require("supertest");
const createApp = require("../backend/src/app");

describe("Backend API", () => {
  it("GET /health returns ok", async () => {
    const app = createApp("*");
    const res = await request(app).get("/health");
    expect(res.statusCode).toBe(200);
    expect(res.body.status).toBe("ok");
  });
});
