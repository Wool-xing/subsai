import React, { useEffect, useRef } from "react";
import { NavigationContainer, NavigationContainerRef } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { Text, View } from "react-native";
import * as Notifications from "expo-notifications";
import ErrorBoundary from "./src/components/ErrorBoundary";
import OfflineBanner from "./src/components/OfflineBanner";
import DashboardScreen from "./src/screens/DashboardScreen";
import SubscriptionListScreen from "./src/screens/SubscriptionListScreen";
import SubscriptionDetailScreen from "./src/screens/SubscriptionDetailScreen";
import OptimizationScreen from "./src/screens/OptimizationScreen";
import AlertScreen from "./src/screens/AlertScreen";
import SettingsScreen from "./src/screens/SettingsScreen";
import LoginScreen from "./src/screens/LoginScreen";
import PrivacyPolicyScreen from "./src/screens/PrivacyPolicyScreen";
import TermsScreen from "./src/screens/TermsScreen";

const Tab = createBottomTabNavigator();
const Stack = createNativeStackNavigator();

function TabIcon({ emoji, focused }: { emoji: string; focused: boolean }) {
  return <Text style={{ fontSize: focused ? 22 : 20, opacity: focused ? 1 : 0.5 }}>{emoji}</Text>;
}

function MainTabs() {
  return (
    <Tab.Navigator screenOptions={{ headerShown: false, tabBarActiveTintColor: "#4f46e5" }}>
      <Tab.Screen name="Dashboard" component={DashboardScreen}
        options={{ tabBarLabel: "仪表盘", tabBarIcon: ({ focused }) => <TabIcon emoji="🏠" focused={focused} /> }} />
      <Tab.Screen name="Subscriptions" component={SubscriptionListScreen}
        options={{ tabBarLabel: "订阅", tabBarIcon: ({ focused }) => <TabIcon emoji="📋" focused={focused} /> }} />
      <Tab.Screen name="Optimize" component={OptimizationScreen}
        options={{ tabBarLabel: "优化", tabBarIcon: ({ focused }) => <TabIcon emoji="💡" focused={focused} /> }} />
      <Tab.Screen name="Alerts" component={AlertScreen}
        options={{ tabBarLabel: "提醒", tabBarIcon: ({ focused }) => <TabIcon emoji="🔔" focused={focused} /> }} />
      <Tab.Screen name="Settings" component={SettingsScreen}
        options={{ tabBarLabel: "我的", tabBarIcon: ({ focused }) => <TabIcon emoji="👤" focused={focused} /> }} />
    </Tab.Navigator>
  );
}

export default function App() {
  const navigationRef = useRef<NavigationContainerRef<any>>(null);

  // Handle notification tap → navigate to relevant screen
  useEffect(() => {
    const subscription = Notifications.addNotificationResponseReceivedListener((response) => {
      const data = response.notification.request.content.data;
      if (data?.subscriptionId) {
        navigationRef.current?.navigate("SubscriptionDetail", { id: data.subscriptionId });
      } else if (data?.screen === "alerts") {
        navigationRef.current?.navigate("Main", { screen: "Alerts" });
      }
    });
    return () => subscription.remove();
  }, []);

  return (
    <ErrorBoundary>
      <NavigationContainer ref={navigationRef}>
        <View style={{ flex: 1 }}>
          <OfflineBanner />
          <Stack.Navigator screenOptions={{ headerShown: false }}>
            <Stack.Screen name="Login" component={LoginScreen} />
            <Stack.Screen name="Main" component={MainTabs} />
            <Stack.Screen name="SubscriptionDetail" component={SubscriptionDetailScreen}
              options={{ headerShown: true, title: "订阅详情" }} />
            <Stack.Screen name="PrivacyPolicy" component={PrivacyPolicyScreen}
              options={{ headerShown: true, title: "隐私政策" }} />
            <Stack.Screen name="Terms" component={TermsScreen}
              options={{ headerShown: true, title: "服务条款" }} />
          </Stack.Navigator>
        </View>
      </NavigationContainer>
    </ErrorBoundary>
  );
}
