import React, { Component } from "react";
import { View, Text, TouchableOpacity, ScrollView } from "react-native";

interface Props {
  children: React.ReactNode;
  fallback?: React.ReactNode;
}

interface State {
  error: Error | null;
  hasError: boolean;
}

export default class ErrorBoundary extends Component<Props, State> {
  state: State = { error: null, hasError: false };

  static getDerivedStateFromError(error: Error): State {
    return { error, hasError: true };
  }

  handleRetry = () => {
    this.setState({ error: null, hasError: false });
  };

  render() {
    if (this.state.hasError) {
      if (this.props.fallback) return this.props.fallback;
      return (
        <View style={{ flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: "#f9fafb", padding: 24 }}>
          <Text style={{ fontSize: 48, marginBottom: 16 }}>⚠️</Text>
          <Text style={{ fontSize: 18, fontWeight: "600", color: "#1f2937", marginBottom: 8 }}>
            页面出现了问题
          </Text>
          <ScrollView style={{ maxHeight: 100, marginBottom: 24 }}>
            <Text style={{ fontSize: 13, color: "#6b7280", textAlign: "center" }}>
              {this.state.error?.message || "未知错误"}
            </Text>
          </ScrollView>
          <TouchableOpacity
            onPress={this.handleRetry}
            style={{ backgroundColor: "#4f46e5", paddingHorizontal: 24, paddingVertical: 12, borderRadius: 8 }}
          >
            <Text style={{ color: "#fff", fontWeight: "600" }}>重试</Text>
          </TouchableOpacity>
        </View>
      );
    }
    return this.props.children;
  }
}
