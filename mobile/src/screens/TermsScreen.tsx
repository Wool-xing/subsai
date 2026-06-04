import React from "react";
import { ScrollView, Text, View } from "react-native";

export default function TermsScreen() {
  return (
    <ScrollView style={{ flex: 1, backgroundColor: "#fff", padding: 20 }}>
      <Text style={{ fontSize: 22, fontWeight: "700", marginBottom: 16, color: "#1f2937" }}>
        服务条款
      </Text>
      <Text style={{ fontSize: 13, color: "#6b7280", marginBottom: 20 }}>
        最后更新日期：2026年6月4日
      </Text>

      <Section title="1. 服务说明">
        SubsAI（"AI订阅管家"）是一款订阅管理工具，帮助用户发现、管理和优化其订阅服务。本应用通过分析用户导入的账单数据，自动识别周期性扣款并提供消费洞察。
      </Section>

      <Section title="2. 用户责任">
        • 您需保证提供的手机号和账单数据真实、准确{"\n"}
        • 您对自己账户下的所有活动负责{"\n"}
        • 不得利用本服务从事任何违法活动{"\n"}
        • 不得尝试破解、反向工程或以其他方式破坏服务安全
      </Section>

      <Section title="3. 服务可用性">
        我们将尽力确保服务的连续性和稳定性，但不保证服务不中断。在以下情况下可能暂停服务：{"\n"}
        • 系统维护或升级{"\n"}
        • 不可抗力因素{"\n"}
        • 法律法规要求
      </Section>

      <Section title="4. 知识产权">
        SubsAI 的名称、标识、界面设计、算法和源代码均受知识产权法律保护。未经许可，不得复制、修改或分发本应用的任何部分。
      </Section>

      <Section title="5. 免责声明">
        • AI分析结果仅供参考，不构成财务建议{"\n"}
        • 订阅识别可能存在误差，请以实际银行记录为准{"\n"}
        • 我们不保证识别率达到100%
      </Section>

      <Section title="6. 服务变更与终止">
        我们保留随时修改或终止服务的权利。如有重大变更，我们将通过应用内通知或短信提前告知。
      </Section>

      <Section title="7. 适用法律">
        本条款受中华人民共和国法律管辖。如有争议，双方应友好协商解决；协商不成的，提交有管辖权的人民法院处理。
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
