import React, { useEffect, useState } from "react";
import { View, Text } from "react-native";
import NetInfo, { NetInfoState } from "@react-native-community/netinfo";

export default function OfflineBanner() {
  const [isOffline, setIsOffline] = useState(false);

  useEffect(() => {
    const unsubscribe = NetInfo.addEventListener((state: NetInfoState) => {
      setIsOffline(!(state.isConnected ?? true));
    });
    return () => unsubscribe();
  }, []);

  if (!isOffline) return null;

  return (
    <View style={{ backgroundColor: "#f59e0b", paddingVertical: 6, paddingHorizontal: 16 }}>
      <Text style={{ color: "#fff", textAlign: "center", fontSize: 13, fontWeight: "500" }}>
        网络连接已断开 — 部分功能不可用
      </Text>
    </View>
  );
}
