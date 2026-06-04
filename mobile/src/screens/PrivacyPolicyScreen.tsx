import React from "react";
import { ScrollView, Text, View } from "react-native";

export default function PrivacyPolicyScreen() {
  return (
    <ScrollView style={{ flex: 1, backgroundColor: "#fff", padding: 20 }}>
      <Text style={{ fontSize: 22, fontWeight: "700", marginBottom: 16, color: "#1f2937" }}>
        隐私政策
      </Text>
      <Text style={{ fontSize: 13, color: "#6b7280", marginBottom: 20 }}>
        最后更新日期：2026年6月4日
      </Text>

      <Section title="1. 信息收集">
        我们收集以下信息：{"\n"}
        • 账户信息：手机号码、密码（加密存储）{"\n"}
        • 账单数据：您导入的支付宝、微信支付、银行账单中的交易记录{"\n"}
        • 订阅信息：从账单中识别出的订阅服务信息{"\n"}
        • 设备信息：设备型号、操作系统版本、应用版本号
      </Section>

      <Section title="2. 信息使用">
        我们使用收集的信息用于：{"\n"}
        • 识别和管理您的订阅服务{"\n"}
        • 提供消费分析和优化建议{"\n"}
        • 发送试用到期、涨价等提醒通知{"\n"}
        • 改进和优化我们的服务质量
      </Section>

      <Section title="3. 数据存储与安全">
        • 您的数据存储在位于中国大陆的阿里云服务器上{"\n"}
        • 密码使用 bcrypt 加密存储，不会以明文形式保存{"\n"}
        • 账单原始数据在分析完成后可选择删除{"\n"}
        • 我们采用行业标准的安全措施保护您的数据
      </Section>

      <Section title="4. 数据共享">
        我们不会出售您的个人数据。仅在以下情况下共享数据：{"\n"}
        • 获得您的明确授权{"\n"}
        • 法律法规要求{"\n"}
        • 与我们的服务提供商共享（如云服务、AI分析），且受保密协议约束
      </Section>

      <Section title="5. 数据删除">
        您可以随时在应用中删除您的账户和所有关联数据。删除后，所有个人信息和账单数据将被永久清除。
      </Section>

      <Section title="6. 联系我们">
        如有隐私相关问题，请联系：{"\n"}
        邮箱：privacy@subsai.app
      </Section>
    </ScrollView>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <View style={{ marginBottom: 20 }}>
      <Text style={{ fontSize: 15, fontWeight: "600", color: "#374151", marginBottom: 8 }}>
        {title}
      </Text>
      <Text style={{ fontSize: 14, color: "#4b5563", lineHeight: 22 }}>
        {children}
      </Text>
    </View>
  );
}
