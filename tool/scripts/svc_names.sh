# ---- 进程名 -> 中文服务名映射 ----
# 下发脚本时由 core/ssh_client.py 自动注入到每个诊断脚本前面，不在 NAS 落盘。
# 新增服务名只改这一处；已知服务显示「中文(进程名)」，未知的原样显示进程名。
svc_cn(){
  case "$1" in
    video_serv*|video_center*|videocenter*)      echo "影视中心" ;;
    photo_serv*|photoserv*)                     echo "相册" ;;
    music_serv*|musicserv*)                     echo "音乐" ;;
    filemgr_serv*|filemgr*|file_manager*)       echo "文件管理" ;;
    storage_serv*|ugvolume*|storage_mgr*)       echo "存储管理" ;;
    diskidle*|disk_idle*)                       echo "硬盘休眠管理" ;;
    ctl_serv*|control_serv*)                    echo "系统控制/控制面板" ;;
    thumb_serv*|thumbnail*)                     echo "缩略图服务" ;;
    search_serv*|searchserv*)                   echo "搜索服务" ;;
    download_serv*|downloadcenter*)             echo "下载中心" ;;
    editor_serv*|editor*)                       echo "文档编辑" ;;
    ebook*|book_serv*|read_serv*)               echo "阅读应用" ;;
    onlyoffice*)                                echo "OnlyOffice 文档" ;;
    cameramgr*|camera_mgr*)                     echo "摄像头管理" ;;
    ai_engine*|aiengine*)                       echo "AI 引擎" ;;
    version_serv*|upgrade_serv*)                echo "系统更新/版本管理" ;;
    syncbackup*|backup_serv*|exbackup_svr*|backup*) echo "同步与备份" ;;
    p2pd*|uglink*|ug_link*)                     echo "绿联云远程连接" ;;
    nas_serv*|nas_svr*)                         echo "NAS 主服务" ;;
    smbftpd*|smbd*|samba*)                      echo "SMB 文件共享" ;;
    nfsd*|nfs*)                                 echo "NFS 文件共享" ;;
    postgresql*|postgres*)                      echo "数据库(PostgreSQL)" ;;
    dockerd*|containerd*|docker*)               echo "Docker 容器服务" ;;
    syncthing*)                                 echo "Syncthing 同步" ;;
    aria2c*|aria2*)                             echo "aria2 下载" ;;
    rsync*)                                     echo "数据同步(rsync)" ;;
    smartctl*|smartd*)                          echo "SMART 硬盘检测" ;;
    updatedb*|locate*)                          echo "文件索引更新" ;;
    cron*|crond*)                               echo "定时任务" ;;
    nginx*|httpd*|apache*)                      echo "Web 服务" ;;
    sshd*)                                      echo "SSH 服务(远程连接自身)" ;;
    java*)                                      echo "Java 应用(多为第三方/容器)" ;;
    python*)                                    echo "Python 应用(多为第三方/容器)" ;;
    node*)                                      echo "Node 应用(多为第三方/容器)" ;;
    *)                                          echo "" ;;
  esac
}
fmt_proc(){
  local cn
  cn=$(svc_cn "$1")
  if [ -n "$cn" ]; then printf '%s(%s)' "$cn" "$1"; else printf '%s' "$1"; fi
}
