import React from "react";
import { Text } from "react-native";
import renderer from "react-test-renderer";
import ErrorBoundary from "../src/components/ErrorBoundary";

function Child() {
  return <Text>OK</Text>;
}

function Buggy() {
  throw new Error("test crash");
}

describe("ErrorBoundary", () => {
  it("renders children when no error", () => {
    const tree = renderer.create(
      <ErrorBoundary><Child /></ErrorBoundary>
    );
    expect(tree.root.findByType(Text).props.children).toBe("OK");
  });

  it("renders fallback when error occurs", () => {
    // Suppress expected error log during test
    const spy = jest.spyOn(console, "error").mockImplementation(() => {});
    const tree = renderer.create(
      <ErrorBoundary><Buggy /></ErrorBoundary>
    );
    // ErrorBoundary should catch and show fallback UI
    const texts = tree.root.findAllByType(Text);
    const hasErrorMessage = texts.some(
      (t) => typeof t.props.children === "string" && t.props.children.includes("test crash")
    );
    expect(hasErrorMessage).toBe(true);
    spy.mockRestore();
  });
});
