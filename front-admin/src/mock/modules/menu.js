// 菜单模块的 mock 数据
export default [
  {
    url: "/admin/menu/get-menu-tree",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: [
          {
            id: 25,
            name: "系统管理",
            path: "/system",
            component: "",
            icon: "Tools",
            sort: 110,
            type: 1,
            permission: "nav:system",
            status: 1,
            children: [
              {
                id: 28,
                name: "组织管理",
                path: "/organization",
                component: "",
                icon: "UserFilled",
                sort: 20,
                type: 2,
                permission: "nav:organization",
                status: 1,
                children: [],
              },
              {
                id: 59,
                name: "权限组管理",
                path: "/permission-group",
                component: "",
                icon: "Lock",
                sort: 30,
                type: 2,
                permission: "nav:permission-group",
                status: 1,
                children: [],
              },
              {
                id: 29,
                name: "菜单管理",
                path: "/menu",
                component: "",
                icon: "Menu",
                sort: 40,
                type: 2,
                permission: "nav:menu",
                status: 1,
                children: [],
              },
              {
                id: 46,
                name: "日志管理",
                path: "/log",
                component: "",
                icon: "Document",
                sort: 50,
                type: 2,
                permission: "nav:log",
                status: 1,
                children: [],
              },
              {
                id: 30,
                name: "个人设置",
                path: "/profile",
                component: "",
                icon: "Setting",
                sort: 60,
                type: 2,
                permission: "",
                status: 1,
                children: [],
              },
            ],
          },
          {
            id: 24,
            name: "仪表盘",
            path: "/dashboard",
            component: "",
            icon: "Odometer",
            sort: 10,
            type: 2,
            permission: "nav:dashboard",
            status: 1,
            children: [],
          },
          {
            id: 73,
            name: "Demo 示例",
            path: "/demo",
            component: "demo/Demo",
            icon: "Star",
            sort: 5,
            type: 2,
            permission: "nav:demo",
            status: 1,
            children: [],
          },
        ],
      };
    },
  },
  {
    url: "/admin/menu/get-menu-list",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: {
          items: [
            {
              id: 24,
              name: "仪表盘",
              path: "/dashboard",
              component: "",
              icon: "Odometer",
              type: 2,
              status: 1,
              pid: null,
              permission: "nav:dashboard",
              sort: 10,
            },
            {
              id: 25,
              name: "系统管理",
              path: "/system",
              component: "",
              icon: "Tools",
              type: 1,
              status: 1,
              pid: null,
              permission: "nav:system",
              sort: 110,
            },
            {
              id: 28,
              name: "组织管理",
              path: "/organization",
              component: "",
              icon: "UserFilled",
              type: 2,
              status: 1,
              pid: 25,
              permission: "nav:organization",
              sort: 20,
            },
            {
              id: 59,
              name: "权限组管理",
              path: "/permission-group",
              component: "",
              icon: "Lock",
              type: 2,
              status: 1,
              pid: 25,
              permission: "nav:permission-group",
              sort: 30,
            },
            {
              id: 29,
              name: "菜单管理",
              path: "/menu",
              component: "",
              icon: "Menu",
              type: 2,
              status: 1,
              pid: 25,
              permission: "nav:menu",
              sort: 40,
            },
            {
              id: 46,
              name: "日志管理",
              path: "/log",
              component: "",
              icon: "Document",
              type: 2,
              status: 1,
              pid: 25,
              permission: "nav:log",
              sort: 50,
            },
            {
              id: 30,
              name: "个人设置",
              path: "/profile",
              component: "",
              icon: "Setting",
              type: 2,
              status: 1,
              pid: 25,
              permission: "",
              sort: 60,
            },
            {
              id: 73,
              name: "Demo 示例",
              path: "/demo",
              component: "demo/Demo",
              icon: "Star",
              type: 2,
              status: 1,
              pid: null,
              permission: "nav:demo",
              sort: 5,
            },
          ],
          total: 8,
        },
      };
    },
  },
  {
    url: "/admin/menu/delete-menu",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/update-menu",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/create-menu",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: {
          id: 74,
          name: "新菜单",
          path: "/demo",
          component: "demo/Demo",
          icon: "Document",
          type: 2,
          status: 1,
          pid: null,
        },
      };
    },
  },
  {
    url: "/admin/menu/import",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/export",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/delete-menus-batch",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/export-selected",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/delete-menus-selected",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
  {
    url: "/admin/menu/update-menus-batch",
    method: "post",
    response: () => {
      return {
        code: 200,
        message: "success",
        data: null,
      };
    },
  },
];
