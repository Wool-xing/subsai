import React, { useEffect, useState, useCallback } from "react";
import { View, Text, ScrollView, TouchableOpacity } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { subscriptions } from "../services/api";
import { cacheGet, cacheSet } from "../services/cache";

export default function SubscriptionListScreen({ navigation }: any) {
  const [subs, setSubs] = useState<any[]>([]);
  const [filter, setFilter] = useState("active");

  useFocusEffect(useCallback(() => {
    const load = async () => {
      const cacheKey = `subscriptions_${filter}`;
      const cached = await cacheGet<any[]>(cacheKey);
      if (cached) setSubs(cached);

      try {
        const r = await subscriptions.list(filter);
        const items = r.data ?? r.items ?? r;
        setSubs(Array.isArray(items) ? items : []);
        await cacheSet(cacheKey, Array.isArray(items) ? items : []);
      } catch {}
    };
    load();
  }, [filter]));

  const tabs = [
    { key: "active", label: "活跃" },
    { key: "paused", label: "暂停" },
    { key: "cancelled", label: "已取消" },
  ];

  return (
    <ScrollView className="flex-1 bg-gray-50">
      <View className="p-4">
        <View className="flex-row gap-2 mb-4">
          {tabs.map(t => (
            <TouchableOpacity
              key={t.key}
              onPress={() => setFilter(t.key)}
              className={`px-3 py-1.5 rounded-lg ${filter === t.key ? "bg-indigo-600" : "bg-white border border-gray-200"}`}
            >
              <Text className={`text-sm ${filter === t.key ? "text-white" : "text-gray-600"}`}>{t.label}</Text>
            </TouchableOpacity>
          ))}
        </View>

        {subs.map((sub: any) => (
          <TouchableOpacity
            key={sub.id}
            onPress={() => navigation.navigate("SubscriptionDetail", { id: sub.id })}
            className="bg-white rounded-lg p-4 mb-2 flex-row justify-between items-center"
          >
            <View>
              <Text className="font-medium">{sub.merchant_name}</Text>
              <Text className="text-xs text-gray-500 mt-0.5">{sub.payment_method} · {sub.billing_cycle}</Text>
            </View>
            <View>
              <Text className="font-medium text-right">¥{sub.amount?.toFixed(2)}</Text>
              {sub.next_billing_date && <Text className="text-xs text-gray-400">下次: {sub.next_billing_date}</Text>}
            </View>
          </TouchableOpacity>
        ))}
        {subs.length === 0 && <Text className="text-center text-gray-400 py-12">暂无订阅</Text>}
      </View>
    </ScrollView>
  );
}
