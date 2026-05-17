import React from "react";
import { View, Text, ScrollView } from "react-native";

export default function OptimizationScreen() {
  return (
    <ScrollView className="flex-1 bg-gray-50">
      <View className="p-4">
        <Text className="text-lg font-semibold mb-4">优化中心</Text>
        <View className="bg-white rounded-xl p-8 items-center">
          <Text className="text-4xl mb-3">💡</Text>
          <Text className="text-lg font-medium mb-2">AI 优化建议</Text>
          <Text className="text-sm text-gray-500 text-center mb-4">
            导入更多账单数据后，AI 将为你生成个性化优化建议
          </Text>
          <View className="flex-row gap-2">
            {["多人订阅合并", "年付vs月付", "替代品推荐"].map(t => (
              <View key={t} className="bg-gray-100 px-3 py-1 rounded"><Text className="text-xs text-gray-400">{t}</Text></View>
            ))}
          </View>
        </View>
      </View>
    </ScrollView>
  );
}
