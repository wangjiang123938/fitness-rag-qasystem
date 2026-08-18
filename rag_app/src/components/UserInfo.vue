<template>
  <!-- Element Plus 弹窗组件 -->
  <el-dialog
      v-model="visible"
      title="编辑个人资料"
      width="400px"
      :close-on-click-modal="false"
      class="profile-dialog"
  >
    <div class="profile-content">
      <!-- 头像区域 -->
      <div class="avatar-wrapper" @click="handleAvatarUpload" style="cursor: pointer;">
        <!-- 核心修改：添加 class="purple-avatar" -->
        <el-avatar :size="140" class="purple-avatar">
          {{ username ? username.charAt(0).toUpperCase() : 'U' }}
        </el-avatar>

        <!-- 悬停显示的遮罩层 -->
        <div class="avatar-overlay">
              <span class="upload-text">
                <el-icon><Upload/></el-icon> 更换
              </span>
        </div>
      </div>

      <!-- 表单区域 -->
      <div class="form-group">
        <label>显示名称</label>
        <el-input v-model="form.displayName" placeholder="请输入显示名称"/>
      </div>

      <div class="form-group">
        <label>用户名</label>
        <el-input v-model="form.username" placeholder="请输入用户名"/>
      </div>

      <!-- 底部提示语 -->
      <p class="tips-text">你的个人资料有助于大家在群聊中认出你。</p>
    </div>

    <!-- 底部按钮 -->
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="handleCancel">取消</el-button>
        <el-button type="primary" class="save-btn" @click="handleSave">保存</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { Camera } from '@element-plus/icons-vue'; // 确保安装了图标库

// --- 逻辑部分留空，请在此处补充你的代码 ---
// 示例变量定义：
const visible = ref(false);
const form = reactive({
  displayName: '',
  username: ''
});

const handleCancel = () => { /* TODO: 关闭弹窗 */ };
const handleSave = () => { /* TODO: 提交数据 */ };</script>

<style scoped>
/* 头像区域样式 */
.avatar-wrapper {
  display: flex;
  justify-content: center;
  margin-bottom: 30px;
  position: relative;
}

.avatar-placeholder {
  width: 80px;
  height: 80px;
  background-color: rgba(0, 0, 0, 0.5); /* 截图中的深青色 */
  border-radius: 50%;
  color: white;
  font-size: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 表单样式 */
.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 12px;
  color: #666;
  margin-bottom: 8px;
}

/* 提示文字 */
.tips-text {
  text-align: center;
  font-size: 12px;
  color: #999;
  margin-top: 10px;
  margin-bottom: 0;
}

/* 按钮样式复刻 */
.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.save-btn {
  background-color: #333 !important; /* 截图中的黑色/深灰色按钮 */
  border-color: #333 !important;
  color: white !important;
}

.save-btn:hover {
  background-color: #555 !important;
  border-color: #555 !important;
}

/* 覆盖 Element Dialog 默认样式以更像截图 */
:deep(.el-dialog__header) {
  text-align: left;
  padding-bottom: 10px;
  border-bottom: none;
}
:deep(.el-dialog__title) {
  font-size: 18px;
  font-weight: bold;
}
</style>