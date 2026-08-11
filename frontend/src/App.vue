<script>
import { ensureLogin } from './utils/auth.js'

export default {
  onLaunch() {
    ensureLogin()
  }
}
</script>

<style>
page {
  background-color: #f7f7f7;
  font-size: 28rpx;
  color: #333;
}
</style>
