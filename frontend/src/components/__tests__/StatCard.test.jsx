import { render, screen } from "@testing-library/react";
import { describe, it, expect } from "vitest";
import StatCard from "../StatCard";

describe("StatCard", () => {
  it("shows title and value", () => {
    render(<StatCard title="System Status" value="connected" />);
    expect(screen.getByText("System Status")).toBeTruthy();
    expect(screen.getByText("connected")).toBeTruthy();
  });
});
