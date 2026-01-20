import { createApp } from 'vue';
import App from './App.vue';
import router from './router';
import axios from 'axios';
import ElementPlus from 'element-plus';
import 'element-plus/dist/index.css';

document.title="多媒体检测";
// 设置基础路径（根据你的后端实际接口地址来修改）
axios.defaults.baseURL = 'http://10.180.85.112:5000';  // 替换为你的后端 API 地址

createApp(App)
  .use(router)
  .use(ElementPlus)
  .mount('#app');
