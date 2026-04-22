import { render, screen } from "@testing-library/react";
import React from "react";
import StatCard from "../frontend/src/components/StatCard";

describe("Frontend component", () => {
  it("renders stat title and value", () => {
    render(<StatCard title="System Status" value="connected" />);
    expect(screen.getByText("System Status")).toBeTruthy();
    expect(screen.getByText("connected")).toBeTruthy();
  });
});
