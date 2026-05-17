import React, { useState, useCallback } from "react";
import { View, Text, ScrollView, TouchableOpacity } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { alerts } from "../services/api";

const typeLabels: Record<string, string> = {
  trial_ending: "试用到期",
  price_increase: "涨价通知",
  unused: "可能未使用",
  anomaly: "异常扣款",
};

export default function AlertScreen() {
  const [items, setItems] = useState<any[]>([]);

  useFocusEffect(useCallback(() => {
    alerts.list().then(r => setItems(r.data)).catch(() => {});
  }, []));

  const markRead = async (id: string) => {
    await alerts.markRead(id).catch(() => {});
    setItems(prev => prev.map(x => x.id === id ? { ...x, is_read: true } : x));
  };

  return (
    <ScrollView className="flex-1 bg-gray-50">
      <View className="p-4">
        <Text className="text-lg font-semibold mb-4">提醒中心</Text>
        {items.map((a: any) => (
          <View key={a.id} className={`bg-white rounded-lg p-4 mb-2 ${a.is_read ? "opacity-60" : ""}`}>
            <View className="flex-row justify-between items-start">
              <View className="flex-1">
                <View className="bg-amber-100 self-start px-2 py-0.5 rounded-full mb-1">
                  <Text className="text-xs text-amber-700">{typeLabels[a.alert_type] || a.alert_type}</Text>
                </View>
                <Text className="font-medium">{a.title}</Text>
                <Text className="text-xs text-gray-500 mt-0.5">{a.body}</Text>
              </View>
              {!a.is_read && (
                <TouchableOpacity onPress={() => markRead(a.id)}>
                  <Text className="text-xs text-indigo-600">已读</Text>
                </TouchableOpacity>
              )}
            </View>
          </View>
        ))}
        {items.length === 0 && <Text className="text-center text-gray-400 py-12">暂无提醒</Text>}
      </View>
    </ScrollView>
  );
}
