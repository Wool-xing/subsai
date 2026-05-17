import React, { useEffect, useState } from "react";
import { View, Text, ScrollView, TouchableOpacity, Alert } from "react-native";
import { subscriptions } from "../services/api";

export default function SubscriptionDetailScreen({ route, navigation }: any) {
  const { id } = route.params;
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    subscriptions.get(id).then(r => setData(r.data)).catch(() => {});
  }, [id]);

  const cancel = () => {
    Alert.alert("确认取消", "确认取消此订阅？", [
      { text: "取消", style: "cancel" },
      { text: "确定", style: "destructive", onPress: async () => { await subscriptions.cancel(id); navigation.goBack(); } },
    ]);
  };

  if (!data) return null;
  const sub = data.subscription;

  return (
    <ScrollView className="flex-1 bg-gray-50">
      <View className="p-4">
        <View className="bg-white rounded-xl p-5 shadow-sm">
          <Text className="text-xl font-bold">{sub.merchant_name}</Text>
          <Text className="text-2xl font-bold mt-2">¥ {sub.amount?.toFixed(2)}</Text>
          <Text className="text-sm text-gray-500">/{sub.billing_cycle === "monthly" ? "月" : sub.billing_cycle}</Text>

          <View className="mt-4 space-y-2">
            <View className="flex-row justify-between"><Text className="text-gray-500">下次扣款</Text><Text>{sub.next_billing_date || "—"}</Text></View>
            <View className="flex-row justify-between"><Text className="text-gray-500">支付方式</Text><Text>{sub.payment_method || "—"}</Text></View>
            <View className="flex-row justify-between"><Text className="text-gray-500">AI置信度</Text><Text>{(sub.confidence * 100).toFixed(0)}%</Text></View>
          </View>

          <TouchableOpacity onPress={cancel} className="bg-red-50 py-3 rounded-lg mt-6">
            <Text className="text-red-600 text-center font-medium">取消订阅</Text>
          </TouchableOpacity>
        </View>

        {data.billing_history?.length > 0 && (
          <View className="bg-white rounded-xl p-5 shadow-sm mt-4">
            <Text className="text-sm font-medium text-gray-500 mb-3">扣款记录</Text>
            {data.billing_history.map((h: any) => (
              <View key={h.id} className="flex-row justify-between py-1.5">
                <Text className="text-gray-500">{h.billed_at?.slice(0, 10)}</Text>
                <Text>¥{h.amount?.toFixed(2)}</Text>
              </View>
            ))}
          </View>
        )}
      </View>
    </ScrollView>
  );
}
