import React, { useState } from "react";
import { View, Text, ScrollView, TouchableOpacity, Alert } from "react-native";
import * as DocumentPicker from "expo-document-picker";
import { bills, clearToken } from "../services/api";

export default function SettingsScreen({ navigation }: any) {
  const [sourceType, setSourceType] = useState<"alipay" | "wechat" | "bank">("alipay");
  const [result, setResult] = useState<any>(null);

  const handleImport = async () => {
    try {
      const res = await DocumentPicker.getDocumentAsync({ type: "text/csv" });
      if (res.canceled) return;
      const file = res.assets[0];
      const r = await bills.import(sourceType, file.uri);
      setResult(r.data);
    } catch (err: any) {
      Alert.alert("导入失败", err.message);
    }
  };

  const logout = async () => {
    await clearToken();
    navigation.replace("Login");
  };

  const tabs = [
    { key: "alipay" as const, label: "支付宝" },
    { key: "wechat" as const, label: "微信支付" },
    { key: "bank" as const, label: "银行卡" },
  ];

  return (
    <ScrollView className="flex-1 bg-gray-50">
      <View className="p-4">
        <View className="bg-white rounded-xl p-5 shadow-sm mb-4">
          <Text className="text-sm font-medium mb-3">账单导入</Text>
          <View className="flex-row gap-2 mb-3">
            {tabs.map(t => (
              <TouchableOpacity key={t.key}
                onPress={() => setSourceType(t.key)}
                className={`px-3 py-1.5 rounded-lg ${sourceType === t.key ? "bg-indigo-600" : "bg-gray-100"}`}
              >
                <Text className={`text-sm ${sourceType === t.key ? "text-white" : "text-gray-600"}`}>{t.label}</Text>
              </TouchableOpacity>
            ))}
          </View>
          <TouchableOpacity onPress={handleImport} className="bg-indigo-50 py-3 rounded-lg">
            <Text className="text-indigo-700 text-center">选择 CSV 文件导入</Text>
          </TouchableOpacity>
          {result && !result.error && (
            <View className="mt-3 p-3 bg-green-50 rounded-lg">
              <Text className="text-sm text-green-700">
                导入 {result.imported_transactions} 条交易，发现 {result.detected_subscriptions} 个订阅
              </Text>
            </View>
          )}
        </View>

        <View className="bg-white rounded-xl p-5 shadow-sm mb-4">
          <Text className="text-sm font-medium mb-3">通知设置</Text>
          {["试用到期提醒", "涨价通知", "异常扣款", "月度报告"].map(item => (
            <View key={item} className="flex-row justify-between items-center py-2">
              <Text className="text-sm">{item}</Text>
              <View className="w-10 h-6 bg-indigo-600 rounded-full" />
            </View>
          ))}
        </View>

        <View className="bg-white rounded-xl p-5 shadow-sm mb-4">
          <TouchableOpacity onPress={() => navigation.navigate("PrivacyPolicy")} className="py-2">
            <Text className="text-sm text-indigo-600">隐私政策</Text>
          </TouchableOpacity>
          <View className="h-px bg-gray-100 my-1" />
          <TouchableOpacity onPress={() => navigation.navigate("Terms")} className="py-2">
            <Text className="text-sm text-indigo-600">服务条款</Text>
          </TouchableOpacity>
        </View>

        <TouchableOpacity onPress={logout} className="bg-white rounded-xl p-5 shadow-sm">
          <Text className="text-red-600 text-center">退出登录</Text>
        </TouchableOpacity>
      </View>
    </ScrollView>
  );
}
