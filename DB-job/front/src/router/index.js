import { createRouter, createWebHistory } from 'vue-router';
import Login from '@/views/Login.vue';
import Register from '@/views/Register.vue';
import Main from '@/views/Main.vue';  // 这个是登录后的页面，假设你已经创建了
import History from '@/views/History.vue';

import { ElMessage } from 'element-plus';
import { title } from 'process';
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
  },
  {
    path: '/main',
    name: 'Main',
    component: Main,
    meta: {
      requiresAuth: true,  // 设置需要权限的页面
    }, 
  },
  {
    path: '/history',
    name: 'History',
    component: History,
    meta: {
      requiresAuth: true,  // 设置需要权限的页面
    },   // 这是用户登录后跳转的页面
  },
  {
    path: '/',
    redirect: '/login',
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// // 全局路由守卫
// router.beforeEach((to, from, next) => {
//   // 检查页面是否需要登录权限
//   if (to.meta.requiresAuth) {
//     // 检查用户是否已登录
//     const isLoggedIn = localStorage.getItem('isLoggedIn'); // 从本地存储读取登录状态 (或者你可以用 Vuex 存储)

//     if (!isLoggedIn) {
//       // 如果没有登录，提示并跳转到登录页面
//       ElMessage.error('请先登录！')
//       // alert('请先登录!');
//       next('/login'); // 跳转到登录页面
//     } else {
//       next(); // 已登录，允许访问目标页面
//     }
//   } else {
//     next(); // 不需要登录的页面，直接放行
//   }
// });

router.beforeEach((to, from, next) => {
  if (to.path === '/login') {
    document.body.style.backgroundImage = "url('../images/background2.png')";
  } else {
    document.body.style.backgroundImage = "none";
  }
  next();
});

export default router;
