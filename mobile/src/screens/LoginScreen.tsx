import React, { useState, useCallback } from "react";
import { View, Text, TextInput, TouchableOpacity, Alert, KeyboardAvoidingView, Platform } from "react-native";
import { useFocusEffect } from "@react-navigation/native";
import { auth, setToken } from "../services/api";
import { registerForPushNotifications, sendTokenToServer } from "../services/notifications";

export default function LoginScreen({ navigation }: any) {
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [isRegister, setIsRegister] = useState(false);

  const submit = async () => {
    try {
      const fn = isRegister ? auth.register : auth.login;
      const res = await fn({ phone, password });
      await setToken(res.data.access_token);
      // Register push notifications in background
      registerForPushNotifications().then((token) => {
        if (token) sendTokenToServer(token);
      });
      navigation.replace("Main");
    } catch (err: any) {
      Alert.alert("错误", err.response?.data?.detail || err.message);
    }
  };

  return (
    <KeyboardAvoidingView behavior={Platform.OS === "ios" ? "padding" : "height"} className="flex-1 bg-white justify-center px-8">
      <Text className="text-2xl font-bold text-center mb-8">SubsAI 订阅管家</Text>
      <TextInput placeholder="手机号" value={phone} onChangeText={setPhone} keyboardType="phone-pad"
        className="border border-gray-300 rounded-lg px-4 py-3 mb-3 text-base" />
      <TextInput placeholder="密码" value={password} onChangeText={setPassword} secureTextEntry
        className="border border-gray-300 rounded-lg px-4 py-3 mb-4 text-base" />
      <TouchableOpacity onPress={submit} className="bg-indigo-600 py-3.5 rounded-lg">
        <Text className="text-white text-center font-semibold">{isRegister ? "注册" : "登录"}</Text>
      </TouchableOpacity>
      <TouchableOpacity onPress={() => setIsRegister(!isRegister)} className="mt-4">
        <Text className="text-center text-gray-500">{isRegister ? "已有账号？去登录" : "没有账号？去注册"}</Text>
      </TouchableOpacity>
    </KeyboardAvoidingView>
  );
}
