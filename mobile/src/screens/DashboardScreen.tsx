import React, { useEffect, useState, useCallback } from "react";
import { View, Text, ScrollView, RefreshControl, TouchableOpacity } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { bills } from "../services/api";
import { cacheGet, cacheSet } from "../services/cache";

const CACHE_KEY = "dashboard";

export default function DashboardScreen({ navigation }: any) {
  const [data, setData] = useState<any>(null);
  const [refreshing, setRefreshing] = useState(false);

  const load = useCallback(async () => {
    // Cache-first: show cached data instantly
    const cached = await cacheGet<any>(CACHE_KEY);
    if (cached) setData(cached);

    try {
      const res = await bills.dashboard();
      const fresh = res.data ?? res;
      setData(fresh);
      await cacheSet(CACHE_KEY, fresh);
    } catch {}
  }, []);

  useFocusEffect(useCallback(() => { load(); }, [load]));

  const onRefresh = async () => { setRefreshing(true); await load(); setRefreshing(false); };

  return (
    <ScrollView className="flex-1 bg-gray-50" refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}>
      <View className="p-4">
        <Text className="text-lg font-semibold mb-4">{new Date().toLocaleDateString("zh-CN", { year: "numeric", month: "long" })}</Text>

        <View className="bg-white rounded-xl p-5 shadow-sm mb-4">
          <Text className="text-sm text-gray-500">本月订阅支出</Text>
          <Text className="text-3xl font-bold mt-1">¥ {data?.monthly_spend?.toFixed(2) || "0.00"}</Text>
          <Text className="text-sm text-gray-500 mt-1">年度预估: ¥ {data?.yearly_projection?.toFixed(0) || "0"}</Text>
        </View>

        <View className="mb-4">
          <Text className="text-sm font-medium text-gray-500 mb-3">活跃订阅 ({data?.active_subscriptions || 0})</Text>
          {data?.subscriptions?.map((sub: any) => (
            <TouchableOpacity
              key={sub.id}
              onPress={() => navigation.navigate("SubscriptionDetail", { id: sub.id })}
              className="bg-white rounded-lg p-4 mb-2 flex-row justify-between items-center"
            >
              <View>
                <Text className="font-medium">{sub.merchant_name}</Text>
                <Text className="text-xs text-gray-500 mt-0.5">
                  {sub.billing_cycle === "monthly" ? "月付" : sub.billing_cycle} · 下次 {sub.next_billing_date || "—"}
                </Text>
              </View>
              <Text className="font-medium">¥{sub.amount?.toFixed(0)}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </View>
    </ScrollView>
  );
}
